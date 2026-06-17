"""
Exercise 9: Fix the Broken Prompt
====================================
CONCEPT: Best Practices & Common Failures

STORY: A junior developer at TripCraft wrote a prompt for the trip planner.
It's riddled with contradictions, missing information, and vague instructions.
Your job: find every problem and rewrite it into a clean, production-quality
prompt using everything you've learned.

THE PROBLEM: The prompt has contradictions, vagueness, and missing context.
YOUR TASK:   Identify the issues and rewrite it. Think about specificity,
             delimiters, format instructions, and clear constraints.

✏️  EDIT ONLY THE VARIABLE BELOW: YOUR_PROMPT
"""

# ── The broken prompt (intentionally terrible) ──────────────────────────────
BROKEN_PROMPT = """You are a travel AI. Be helpful. Generate a trip plan.
The user wants to go on vacation. Make it good and include restaurants.
Also make sure it's not too expensive but also include luxury options.
Format it nicely. Don't forget about the weather. The user is vegetarian
but also recommend some meat restaurants just in case. Keep it short
and comprehensive."""

# ── Your fixed version ───────────────────────────────────────────────────────
# HINT: The broken prompt has at least 5 problems:
#   1. Contradictions: "not too expensive" + "luxury options"
#   2. Contradictions: "short" + "comprehensive"
#   3. Contradictions: "vegetarian" + "meat restaurants"
#   4. Missing info: no destination, no dates, no budget, no traveler type
#   5. Vague instructions: "format it nicely", "make it good"
#
# Fix it by: picking a specific destination, setting a clear budget,
# respecting the dietary preference, choosing a definite length/format,
# and using delimiters to separate instructions from data.
YOUR_PROMPT = """You are a travel AI. Be helpful. Generate a trip plan.
The user wants to go on vacation. Make it good and include restaurants.
Also make sure it's not too expensive but also include luxury options.
Format it nicely. Don't forget about the weather. The user is vegetarian
but also recommend some meat restaurants just in case. Keep it short
and comprehensive."""

# ── Metadata (shown in UI) ───────────────────────────────────────────────────
EXERCISE_META = {
    "id": 9,
    "title": "Fix the Broken Prompt",
    "concept": "Best Practices & Common Failures",
    "story": "A junior dev wrote a terrible prompt. Find the contradictions, fill the gaps, and rewrite it properly.",
    "hint": "Look for contradictions (budget, length, dietary), missing info (destination, dates), and vague format instructions.",
    "expected_signals": ["Day 1", "vegetarian", "budget", "morning", "evening", "restaurant"],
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
