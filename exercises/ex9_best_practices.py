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
YOUR_PROMPT = """
You are TripCraft's itinerary assistant.

TRAVELER DETAILS:
- Destination: Goa (North Goa focus)
- Duration: 4 days / 3 nights
- Travelers: 2 adults
- Budget: ₹15,000 total (excluding flights)
- Dietary preference: strictly vegetarian
- Travel style: relaxed beach holiday with some local culture

TASK:
Create a 4-day itinerary. For each day include:
- One morning activity with location name
- One afternoon activity with location name
- One vegetarian restaurant recommendation with a dish to try
- Estimated daily spend in ₹

FORMAT:
Use "Day 1:", "Day 2:" etc. as headers.
Keep each day to 150 words or less.
Total budget across all 4 days must not exceed ₹15,000.
"""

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
from llm_config import HumanMessage, evaluate_with_llm

# Contradiction pairs from the BROKEN_PROMPT — these should NOT coexist in YOUR_PROMPT
_CONTRADICTION_PAIRS = [
    ("not too expensive", "luxury"),
    ("short", "comprehensive"),
    ("vegetarian", "meat"),
]

def run(llm):
    broken_result = llm.invoke([HumanMessage(content=BROKEN_PROMPT)]).content
    your_result = llm.invoke([HumanMessage(content=YOUR_PROMPT)]).content
    return {
        "broken": {"prompt": BROKEN_PROMPT, "output": broken_result},
        "yours": {"prompt": YOUR_PROMPT, "output": your_result},
    }

def evaluate(llm, result):
    your_prompt = result["yours"]["prompt"].lower()
    your_output = result["yours"]["output"]

    # ── Contradiction check on the prompt text ────────────────────────────────
    contradiction_results = {}
    for a, b in _CONTRADICTION_PAIRS:
        both_present = (a in your_prompt) and (b in your_prompt)
        contradiction_results[f'No "{a}" + "{b}" conflict'] = not both_present

    # ── Missing info checks on the prompt ────────────────────────────────────
    has_destination = any(
        w in your_prompt for w in ["tokyo", "paris", "bali", "rome", "kyoto", "london", "dubai", "goa", "kerala", "day", "night"]
    )
    has_budget = any(w in your_prompt for w in ["budget", "₹", "$", "usd", "price", "cost", "inr"])
    has_format = any(w in your_prompt for w in ["format", "json", "list", "bullet", "day 1", "morning"])

    info_checks = {
        "Specifies a destination": has_destination,
        "Includes a budget constraint": has_budget,
        "Specifies output format": has_format,
    }

    all_checks = {**contradiction_results, **info_checks}
    passed = sum(1 for v in all_checks.values() if v)
    deterministic_score = round(passed / len(all_checks) * 100)

    # ── LLM judge on the output quality ──────────────────────────────────────
    llm_eval = evaluate_with_llm(llm, your_output, [
        {
            "name": "Destination Specificity",
            "description": "Does the output include a specific destination with concrete details?",
        },
        {
            "name": "Dietary Consistency",
            "description": "Is there a single, consistent dietary preference applied throughout?",
        },
        {
            "name": "Structural Clarity",
            "description": "Is the output well-organized with a clear, unambiguous format?",
        },
    ])

    overall = round(deterministic_score * 0.5 + llm_eval["overall"] * 0.5)

    return {
        "type": "hybrid",
        "overall": overall,
        "checks": all_checks,
        "llm_criteria": llm_eval["criteria"],
    }
