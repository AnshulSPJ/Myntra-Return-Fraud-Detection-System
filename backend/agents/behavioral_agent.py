from backend.agents.base_agent import BaseAgent
from backend.prompts.behavioral_prompts import BEHAVIORAL_SYSTEM_PROMPT, format_browsing_data


class BehavioralAgent(BaseAgent):
    """Analyzes browsing patterns. LOW weight signal."""

    def analyze(self, context: dict) -> dict:
        user_prompt = format_browsing_data(context)
        return self.call_llm(
            system_prompt=BEHAVIORAL_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            reasoning_effort="low",
        )
