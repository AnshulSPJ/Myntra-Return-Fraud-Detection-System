from backend.agents.base_agent import BaseAgent
from backend.prompts.reasoning_prompts import REASONING_SYSTEM_PROMPT, format_reasoning_input


class ReasoningAgent(BaseAgent):
    """Cross-reference reasoning across 4 intelligence layers."""

    def analyze(self, context: dict, behavioral_output: dict) -> dict:
        user_prompt = format_reasoning_input(context, behavioral_output)
        return self.call_llm(
            system_prompt=REASONING_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            reasoning_effort="high",
        )
