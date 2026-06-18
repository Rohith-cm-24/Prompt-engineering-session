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
import json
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


def evaluate_with_llm(llm, output: str, criteria: list) -> dict:
    """
    LLM-as-judge evaluator. Scores an output against rubric criteria.

    Args:
        llm: LiteLLMChat instance
        output: The text output to evaluate
        criteria: List of {"name": str, "description": str} dicts

    Returns:
        {
          "type": "llm_judge",
          "overall": int (0-100),
          "criteria": [{"name": str, "score": int (1-5), "reason": str}]
        }
    """
    criteria_text = "\n".join(
        f'{i + 1}. {c["name"]}: {c["description"]}'
        for i, c in enumerate(criteria)
    )

    # For long outputs, preserve both the beginning (structure/content) and
    # the end (self-evaluations, summaries) so neither gets cut off.
    if len(output) > 3000:
        output_sample = (
            output[:1800]
            + "\n\n[... middle section omitted for brevity ...]\n\n"
            + output[-1200:]
        )
    else:
        output_sample = output

    prompt = f"""You are an expert evaluator assessing the quality of AI prompt engineering outputs.

Rate the following output on each criterion using a scale of 1 to 5:
  1 = Very Poor  2 = Poor  3 = Acceptable  4 = Good  5 = Excellent

EVALUATION CRITERIA:
{criteria_text}

OUTPUT TO EVALUATE:
\"\"\"
{output_sample}
\"\"\"

Respond with ONLY valid JSON — no markdown fences, no extra text:
{{
  "criteria": [
    {{"name": "CriterionName", "score": 4, "reason": "One concise sentence."}}
  ],
  "overall": 75
}}

Rules:
- "overall" is a 0-100 score = round(average_of_all_scores / 5 * 100)
- Include every criterion in the same order as listed above
- "reason" must be a single sentence, under 15 words"""

    response = llm.invoke([HumanMessage(content=prompt)])
    raw = response.content.strip()

    # Strip markdown code fences if model wraps in them
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = parts[1] if len(parts) > 1 else raw
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    parsed = json.loads(raw)
    parsed["type"] = "llm_judge"
    return parsed
