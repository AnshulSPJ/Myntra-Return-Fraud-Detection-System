import time
from backend.agents.base_agent import get_openai_client
from backend.agents.context_agent import ContextAgent
from backend.agents.behavioral_agent import BehavioralAgent
from backend.agents.reasoning_agent import ReasoningAgent
from backend.agents.conversation_agent import ConversationAgent
from backend.agents.decision_agent import DecisionAgent
from backend.agents.learning_agent import LearningAgent
from backend.services import return_service
from backend.database import get_db
from backend.config import OPENAI_MODEL


def _summarize_context(ctx: dict) -> dict:
    """Create a compact summary of the context dict for pipeline display."""
    user = ctx.get("user_profile", {})
    trust = ctx.get("trust_score", {})
    item = ctx.get("current_item", {})
    return {
        "user": f"{user.get('full_name', '?')} (ID {user.get('user_id', '?')})",
        "trust_score": trust.get("overall_trust_score"),
        "persona": trust.get("persona_type"),
        "item": item.get("product_name", "?"),
        "return_reason": ctx.get("return_reason", ""),
        "days_since_delivery": ctx.get("days_since_delivery"),
        "return_history_count": len(ctx.get("return_history", [])),
        "browsing_sessions_count": len(ctx.get("browsing_sessions", [])),
    }


class ReturnOrchestrator:
    """Coordinates all 6 agents to process a return request."""

    def __init__(self):
        client = get_openai_client()
        model = OPENAI_MODEL
        self.context_agent = ContextAgent()
        self.behavioral_agent = BehavioralAgent(client, model)
        self.reasoning_agent = ReasoningAgent(client, model)
        self.conversation_agent = ConversationAgent(client, model)
        self.decision_agent = DecisionAgent(client, model)
        self.learning_agent = LearningAgent(client, model)

        # State stored per return processing session
        self._context = {}
        self._behavioral = {}
        self._reasoning = {}

        # Pipeline log: list of step dicts
        self._pipeline_log = []

    def _log_step(self, agent_name: str, reasoning_effort: str,
                  input_summary: dict, output: dict, elapsed_ms: int):
        self._pipeline_log.append({
            "step": len(self._pipeline_log) + 1,
            "agent": agent_name,
            "reasoning_effort": reasoning_effort,
            "input_summary": input_summary,
            "output": output,
            "elapsed_ms": elapsed_ms,
        })

    def get_pipeline_log(self) -> list:
        return list(self._pipeline_log)

    def initiate_return(self, user_id: int, order_id: int, item_id: int,
                         return_reason: str, return_reason_detail: str = "") -> dict:
        """Start the return flow. Returns the AI greeting and return_id."""
        start = time.time()
        self._pipeline_log = []

        with get_db() as conn:
            # Step 1: Create return record
            return_id = return_service.create_return(
                conn, user_id, order_id, item_id,
                return_reason, return_reason_detail
            )

            # Step 2: Context Agent - assemble all data
            t0 = time.time()
            self._context = self.context_agent.assemble_context(
                conn, user_id, order_id, item_id,
                return_reason, return_reason_detail
            )
            ctx_summary = _summarize_context(self._context)
            self._log_step(
                "Context Agent", "none (no LLM)",
                {"user_id": user_id, "order_id": order_id, "item_id": item_id,
                 "return_reason": return_reason},
                ctx_summary,
                int((time.time() - t0) * 1000),
            )

            # Step 3: Behavioral Agent - analyze browsing patterns
            t0 = time.time()
            self._behavioral = self.behavioral_agent.analyze(self._context)
            self._log_step(
                "Behavioral Agent", "low",
                {"browsing_sessions": len(self._context.get("browsing_sessions", [])),
                 "browsing_events": len(self._context.get("browsing_events", []))},
                self._behavioral,
                int((time.time() - t0) * 1000),
            )

            # Step 4: Reasoning Agent - cross-reference analysis
            t0 = time.time()
            self._reasoning = self.reasoning_agent.analyze(self._context, self._behavioral)
            self._log_step(
                "Reasoning Agent", "high",
                {"context_keys": list(self._context.keys()),
                 "behavioral_risk": self._behavioral.get("risk_level")},
                self._reasoning,
                int((time.time() - t0) * 1000),
            )

            # Step 5: Conversation Agent - generate greeting
            t0 = time.time()
            greeting = self.conversation_agent.generate_greeting(self._context, self._reasoning)
            self._log_step(
                "Conversation Agent (greeting)", "none",
                {"reasoning_risk": self._reasoning.get("overall_risk_level"),
                 "fraud_signals_count": len(self._reasoning.get("fraud_signals", []))},
                greeting,
                int((time.time() - t0) * 1000),
            )

            # Save greeting to conversation table
            return_service.save_conversation_message(
                conn, return_id, "ai", greeting["message"],
                greeting.get("message_type", "greeting"),
                options=greeting.get("options"),
            )

        elapsed_ms = int((time.time() - start) * 1000)

        return {
            "return_id": return_id,
            "ai_message": greeting["message"],
            "options": greeting.get("options"),
            "decision": None,
            "confidence": None,
            "reasoning": None,
            "return_window_days": None,
            "alternatives": None,
            "processing_time_ms": elapsed_ms,
            "pipeline_log": self._pipeline_log,
        }

    def handle_message(self, return_id: int, user_message: str) -> dict:
        """Process a user message in an ongoing return conversation."""
        start = time.time()
        # Keep previous pipeline log; new steps get appended
        msg_pipeline_start = len(self._pipeline_log)

        with get_db() as conn:
            # Save user message
            return_service.save_conversation_message(
                conn, return_id, "user", user_message, "response"
            )

            # Get conversation history
            conversation_history = return_service.get_conversation_history(conn, return_id)

            # Refresh context if not already loaded
            if not self._context:
                ret = return_service.get_return_detail(conn, return_id)
                if ret:
                    t0 = time.time()
                    self._context = self.context_agent.assemble_context(
                        conn, ret["user_id"], ret["order_id"], ret["item_id"],
                        ret.get("return_reason", ""), ret.get("return_reason_detail", "")
                    )
                    self._log_step(
                        "Context Agent (refresh)", "none (no LLM)",
                        {"return_id": return_id},
                        _summarize_context(self._context),
                        int((time.time() - t0) * 1000),
                    )
                    t0 = time.time()
                    self._behavioral = self.behavioral_agent.analyze(self._context)
                    self._log_step(
                        "Behavioral Agent (refresh)", "low",
                        {"browsing_sessions": len(self._context.get("browsing_sessions", []))},
                        self._behavioral,
                        int((time.time() - t0) * 1000),
                    )
                    t0 = time.time()
                    self._reasoning = self.reasoning_agent.analyze(self._context, self._behavioral)
                    self._log_step(
                        "Reasoning Agent (refresh)", "high",
                        {"behavioral_risk": self._behavioral.get("risk_level")},
                        self._reasoning,
                        int((time.time() - t0) * 1000),
                    )

            # Conversation Agent decides: ask more or hand off to decision
            t0 = time.time()
            conv_response = self.conversation_agent.generate_response(
                self._context, self._reasoning, conversation_history, user_message
            )
            self._log_step(
                "Conversation Agent (response)", "none",
                {"user_message": user_message,
                 "history_length": len(conversation_history),
                 "ready_for_decision": conv_response.get("ready_for_decision", False)},
                conv_response,
                int((time.time() - t0) * 1000),
            )

            if conv_response.get("ready_for_decision", False):
                return self._make_decision(conn, return_id, conversation_history, conv_response, start)

            # Not ready for decision - save AI question and return
            return_service.save_conversation_message(
                conn, return_id, "ai", conv_response["message"],
                conv_response.get("message_type", "question"),
                options=conv_response.get("options"),
            )

        elapsed_ms = int((time.time() - start) * 1000)
        return {
            "return_id": return_id,
            "ai_message": conv_response["message"],
            "options": conv_response.get("options"),
            "decision": None,
            "confidence": None,
            "reasoning": None,
            "return_window_days": None,
            "alternatives": None,
            "processing_time_ms": elapsed_ms,
            "pipeline_log": self._pipeline_log,
        }

    def _make_decision(self, conn, return_id: int, conversation_history: list,
                        conv_response: dict, start_time: float) -> dict:
        """Run the decision pipeline and deliver the result."""
        # Re-run reasoning with conversation data
        t0 = time.time()
        self._reasoning = self.reasoning_agent.analyze(self._context, self._behavioral)
        self._log_step(
            "Reasoning Agent (final)", "high",
            {"context_keys": list(self._context.keys()),
             "behavioral_risk": self._behavioral.get("risk_level")},
            self._reasoning,
            int((time.time() - t0) * 1000),
        )

        # Decision Agent
        t0 = time.time()
        decision_data = self.decision_agent.decide(
            self._context, self._behavioral, self._reasoning, conversation_history
        )
        self._log_step(
            "Decision Agent", "medium",
            {"reasoning_risk": self._reasoning.get("overall_risk_level"),
             "fraud_signals": self._reasoning.get("fraud_signals", []),
             "conversation_turns": len(conversation_history)},
            decision_data,
            int((time.time() - t0) * 1000),
        )

        elapsed_ms = int((time.time() - start_time) * 1000)
        decision_data["processing_time_ms"] = elapsed_ms

        # Save fraud signals
        signals = self._reasoning.get("fraud_signals", [])
        if signals:
            return_service.save_fraud_signals(conn, return_id, signals)

        # Save AI decision
        return_service.save_ai_decision(conn, return_id, decision_data)

        # Conversation Agent wraps the decision in a friendly message
        t0 = time.time()
        delivery = self.conversation_agent.deliver_decision(self._context, decision_data)
        self._log_step(
            "Conversation Agent (delivery)", "none",
            {"decision": decision_data.get("decision"),
             "confidence": decision_data.get("confidence_score")},
            delivery,
            int((time.time() - t0) * 1000),
        )

        final_message = delivery.get("message", conv_response.get("message", ""))

        # Save the decision delivery message
        return_service.save_conversation_message(
            conn, return_id, "ai", final_message, "decision_delivery"
        )

        return {
            "return_id": return_id,
            "ai_message": final_message,
            "options": None,
            "decision": decision_data.get("decision"),
            "confidence": decision_data.get("confidence_score"),
            "reasoning": decision_data.get("reasoning"),
            "return_window_days": decision_data.get("recommended_return_window"),
            "alternatives": decision_data.get("alternatives"),
            "processing_time_ms": elapsed_ms,
            "pipeline_log": self._pipeline_log,
        }
