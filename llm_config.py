"""
llm_config.py — LiteLLM-based LLM configuration.
Switch models by changing LITELLM_MODEL in your .env file.

Two modes:
  1. Direct provider key (no proxy needed):
       LITELLM_API_KEY=sk-...          # your OpenAI / Anthropic / Google key
       LITELLM_MODEL=gpt-4o-mini

  2. LiteLLM proxy / gateway (virtual key):
       LITELLM_API_KEY=sk-...          # key issued by your LiteLLM proxy
       LITELLM_API_BASE=https://...    # proxy URL — required in this mode
       LITELLM_MODEL=gpt-4o-mini
"""
import os
from pathlib import Path

from dotenv import load_dotenv
import litellm

load_dotenv(Path(__file__).parent / ".env")

MODEL = os.getenv("LITELLM_MODEL", "gpt-4o-mini")
API_KEY = os.getenv("LITELLM_API_KEY")
API_BASE = os.getenv("LITELLM_API_BASE")


class HumanMessage:
    def __init__(self, content: str):
        self.content = content
        self.role = "user"


class SystemMessage:
    def __init__(self, content: str):
        self.content = content
        self.role = "system"


class _Response:
    def __init__(self, text: str):
        self.content = text


class LiteLLMChat:
    def __init__(self, model: str, api_key: str | None, api_base: str | None):
        self.model = model
        self.api_key = api_key
        self.api_base = api_base

    def invoke(self, messages):
        if not self.api_key:
            raise ValueError(
                "LITELLM_API_KEY is not set. Add it to your .env file."
            )

        msg_dicts = [{"role": m.role, "content": m.content} for m in messages]
        kwargs = {
            "model": self.model,
            "messages": msg_dicts,
            "api_key": self.api_key,
        }
        if self.api_base:
            kwargs["api_base"] = self.api_base

        try:
            response = litellm.completion(**kwargs)
        except Exception as e:
            err = str(e)
            if not self.api_base and ("Missing credentials" in err or "Incorrect API key" in err):
                raise ValueError(
                    "This key doesn't work as a direct provider key. "
                    "If it's a LiteLLM proxy virtual key, add LITELLM_API_BASE to .env. "
                    "Otherwise use a direct OpenAI / Anthropic / Google API key."
                ) from e
            raise

        return _Response(response.choices[0].message.content)


def get_llm():
    return LiteLLMChat(model=MODEL, api_key=API_KEY, api_base=API_BASE)
