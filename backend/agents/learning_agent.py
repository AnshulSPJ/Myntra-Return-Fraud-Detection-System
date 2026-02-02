from backend.agents.base_agent import BaseAgent
from backend.prompts.learning_prompts import LEARNING_SYSTEM_PROMPT, format_learning_input


class LearningAgent(BaseAgent):
    """Processes feedback from manual reviews for continuous learning."""

    def process_feedback(self, original_decision: dict, manual_review: dict) -> dict:
        user_prompt = format_learning_input(original_decision, manual_review)
        return self.call_llm(
            system_prompt=LEARNING_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            reasoning_effort="low",
        )
