"""
Exercise 1: The Power of Specificity
=====================================
CONCEPT: Prompt Engineering basics — vague vs specific prompts

STORY: TripCraft's itinerary generator is producing generic, useless output.
Users are complaining. Your job: fix the prompt so it generates a real,
useful itinerary.

THE PROBLEM: The current prompt is way too vague.
YOUR TASK:   Make it specific. Tell the model exactly what format,
             what details, and what constraints to follow.

✏️  EDIT ONLY THE VARIABLE BELOW: BROKEN_PROMPT and YOUR_PROMPT
"""

# ── What NOT to do (this is intentionally bad) ──────────────────────────────
BROKEN_PROMPT = "Give me a travel itinerary."

# ── Your fixed version ───────────────────────────────────────────────────────
# HINT: Think about — destination, duration, number of days, traveler type,
#       what each day should contain, level of detail, tone.
YOUR_PROMPT = """
Give me a travel itinerary.
"""

# ── Metadata (shown in UI) ───────────────────────────────────────────────────
EXERCISE_META = {
    "id": 1,
    "title": "The Power of Specificity",
    "concept": "Basic Prompt Engineering",
    "story": "TripCraft's itinerary generator returns generic fluff. Users are frustrated. Fix the prompt.",
    "hint": "Think: destination, duration, traveler type, daily structure, tone, and output format.",
    "expected_signals": ["Day 1", "Day 2", "morning", "evening", "specific city or landmark"],
}

# ── DO NOT EDIT BELOW THIS LINE ─────────────────────────────────────────────
from llm_config import HumanMessage

def run(llm):
    broken_result = llm.invoke([HumanMessage(content=BROKEN_PROMPT)]).content
    your_result = llm.invoke([HumanMessage(content=YOUR_PROMPT)]).content
    return {
        "broken": {"prompt": BROKEN_PROMPT, "output": broken_result},
        "yours": {"prompt": YOUR_PROMPT, "output": your_result},
    }
