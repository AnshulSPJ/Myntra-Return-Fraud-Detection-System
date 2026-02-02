from backend.agents.base_agent import BaseAgent
from backend.prompts.decision_prompts import DECISION_SYSTEM_PROMPT, format_decision_input


class DecisionAgent(BaseAgent):
    """Makes final APPROVE / SOFT_DECLINE / ESCALATE decision."""

    def decide(self, context: dict, behavioral_output: dict,
               reasoning_output: dict, conversation_data: list) -> dict:
        user_prompt = format_decision_input(
            context, behavioral_output, reasoning_output, conversation_data
        )
        return self.call_llm(
            system_prompt=DECISION_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            reasoning_effort="medium",
        )
