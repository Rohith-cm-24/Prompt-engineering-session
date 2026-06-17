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
Recommend 3 restaurants in {city} for a {dietary} traveler.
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
