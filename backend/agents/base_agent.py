import json
import openai
from backend.config import OPENAI_API_KEY, OPENAI_MODEL


def get_openai_client():
    return openai.OpenAI(api_key=OPENAI_API_KEY)


class BaseAgent:
    def __init__(self, client=None, model: str = None):
        self.client = client or get_openai_client()
        self.model = model or OPENAI_MODEL

    def call_llm(self, system_prompt: str, user_prompt: str,
                 reasoning_effort: str = "none",
                 temperature: float = None) -> dict:
        """Call OpenAI GPT-5.2 with reasoning effort and JSON response format."""
        kwargs = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "response_format": {"type": "json_object"},
        }

        # GPT-5.2 reasoning_effort as top-level parameter
        if reasoning_effort and reasoning_effort != "none":
            kwargs["reasoning_effort"] = reasoning_effort

        # Only set temperature when not using reasoning (reasoning mode ignores it)
        if temperature is not None and reasoning_effort in (None, "none"):
            kwargs["temperature"] = temperature

        response = self.client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content
        return json.loads(content)
