from backend.agents.base_agent import BaseAgent
from backend.prompts.conversation_prompts import (
    CONVERSATION_SYSTEM_PROMPT,
    DECISION_DELIVERY_PROMPT,
    format_greeting_input,
    format_conversation_input,
    format_decision_delivery,
)


class ConversationAgent(BaseAgent):
    """Generates culturally sensitive chatbot responses. Max 3 questions."""

    def generate_greeting(self, context: dict, reasoning_output: dict) -> dict:
        user_prompt = format_greeting_input(context, reasoning_output)
        return self.call_llm(
            system_prompt=CONVERSATION_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            reasoning_effort="none",
            temperature=0.7,
        )

    def generate_response(self, context: dict, reasoning_output: dict,
                           conversation_history: list, user_message: str) -> dict:
        user_prompt = format_conversation_input(
            context, reasoning_output, conversation_history, user_message
        )
        return self.call_llm(
            system_prompt=CONVERSATION_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            reasoning_effort="none",
            temperature=0.7,
        )

    def deliver_decision(self, context: dict, decision_data: dict) -> dict:
        user_prompt = format_decision_delivery(context, decision_data)
        return self.call_llm(
            system_prompt=DECISION_DELIVERY_PROMPT,
            user_prompt=user_prompt,
            reasoning_effort="none",
            temperature=0.7,
        )
