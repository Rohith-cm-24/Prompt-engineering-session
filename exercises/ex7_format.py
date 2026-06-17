"""
Exercise 7: Output Formatting
================================
CONCEPT: Explicit format instructions enable downstream parsing.

STORY: TripCraft's restaurant recommendation feature feeds into a
mobile card UI. The frontend expects a strict JSON array. But the AI
returns markdown prose with bullet points, random asterisks, and
sometimes a preamble like "Sure! Here are some restaurants...".
The JSON parser crashes. Every. Single. Time.

THE PROBLEM: No format instruction = unparseable output.
YOUR TASK:   Force the output to be a valid JSON array with exactly
             this schema per restaurant:
             {
               "name": string,
               "cuisine": string,
               "price_range": "₹" | "₹₹" | "₹₹₹",
               "must_try": string,
               "vibe": string
             }

✏️  EDIT ONLY THE VARIABLE BELOW: YOUR_PROMPT
    (use {city} and {dietary} as placeholders)
"""

# ── Test inputs ───────────────────────────────────────────────────────────────
TEST_CITY = "Mysore"
TEST_DIETARY = "vegetarian"

# ── Broken version (returns prose) ───────────────────────────────────────────
BROKEN_PROMPT = "Recommend 3 restaurants in {city} for a {dietary} traveler."

# ── Your fixed version ────────────────────────────────────────────────────────
# HINT: Tell the model:
#   1. Output ONLY a JSON array — no preamble, no markdown fences
#   2. Exactly 3 items
#   3. Each item must have: name, cuisine, price_range, must_try, vibe
#   Pro tip: show an example of ONE valid item in the prompt.
YOUR_PROMPT = """
Recommend 3 restaurants in {city} suitable for a {dietary} traveler.

Return ONLY a valid JSON array — no preamble, no explanation, no markdown fences.
Exactly 3 restaurant objects. Each object must have these exact keys:

{{
  "name": "restaurant name",
  "cuisine": "cuisine type",
  "price_range": "₹" | "₹₹" | "₹₹₹",
  "must_try": "one specific dish to order",
  "vibe": "one sentence describing the atmosphere"
}}

Output the raw JSON array only. Start your response with [ and end with ].
"""

# ── Metadata ─────────────────────────────────────────────────────────────────
EXERCISE_META = {
    "id": 7,
    "title": "Output Formatting",
    "concept": "Output Formatting",
    "story": "The frontend expects clean JSON. The AI returns prose. Make it output exactly the schema we need.",
    "hint": "Specify: JSON only, no preamble, no markdown. Show a sample item. Name every required field.",
    "expected_signals": ['"name"', '"cuisine"', '"price_range"', '"must_try"', '"vibe"', "[", "]"],
}

# ── DO NOT EDIT BELOW THIS LINE ─────────────────────────────────────────────
import json
from llm_config import HumanMessage

_REQUIRED_KEYS = {"name", "cuisine", "price_range", "must_try", "vibe"}
_VALID_PRICE_RANGES = {"₹", "₹₹", "₹₹₹"}

def run(llm):
    broken_result = llm.invoke([
        HumanMessage(content=BROKEN_PROMPT.format(city=TEST_CITY, dietary=TEST_DIETARY))
    ]).content

    your_result = llm.invoke([
        HumanMessage(content=YOUR_PROMPT.format(city=TEST_CITY, dietary=TEST_DIETARY))
    ]).content

    # Try to parse yours as JSON to show if it worked
    json_valid = False
    try:
        parsed = json.loads(your_result.strip())
        json_valid = isinstance(parsed, list)
    except Exception:
        json_valid = False

    return {
        "broken": {"prompt": BROKEN_PROMPT, "output": broken_result},
        "yours": {"prompt": YOUR_PROMPT, "output": your_result},
        "json_valid": json_valid,
    }

def evaluate(llm, result):
    output = result["yours"]["output"].strip()
    checks = {}

    try:
        # Strip markdown fences if model wraps output
        clean = output
        if clean.startswith("```"):
            parts = clean.split("```")
            clean = parts[1] if len(parts) > 1 else clean
            if clean.startswith("json"):
                clean = clean[4:]
            clean = clean.strip()

        parsed = json.loads(clean)
        checks["Valid JSON"] = True
        checks["Is an array"] = isinstance(parsed, list)
        checks["Exactly 3 items"] = isinstance(parsed, list) and len(parsed) == 3

        if isinstance(parsed, list) and len(parsed) > 0:
            all_keys = all(_REQUIRED_KEYS.issubset(set(item.keys())) for item in parsed)
            checks["All 5 required keys present"] = all_keys
            valid_prices = all(
                item.get("price_range") in _VALID_PRICE_RANGES
                for item in parsed
            )
            checks["price_range uses ₹/₹₹/₹₹₹"] = valid_prices
        else:
            checks["All 5 required keys present"] = False
            checks["price_range uses ₹/₹₹/₹₹₹"] = False

    except (json.JSONDecodeError, Exception):
        checks = {
            "Valid JSON": False,
            "Is an array": False,
            "Exactly 3 items": False,
            "All 5 required keys present": False,
            "price_range uses ₹/₹₹/₹₹₹": False,
        }

    passed = sum(1 for v in checks.values() if v)
    total = len(checks)
    overall = round(passed / total * 100)

    return {
        "type": "deterministic",
        "overall": overall,
        "checks": checks,
    }
