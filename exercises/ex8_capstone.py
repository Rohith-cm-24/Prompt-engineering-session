"""
Exercise 8: Rubric-Based Prompting (CAPSTONE)
===============================================
CONCEPT: Embed evaluation criteria directly in the prompt for self-improving outputs.

STORY: You've learned all the techniques. Now combine them.
TripCraft's flagship feature is the full trip planner. A user has
submitted their trip details. Build a production-quality prompt that:

  ✅ Uses a strong system prompt with persona
  ✅ Injects user context (preferences, budget, past trips)
  ✅ Requests structured, parseable output
  ✅ Uses chain-of-thought for the planning logic
  ✅ Embeds a rubric — asks the model to self-evaluate its own output

THE PROBLEM: The current prompt is a barebones placeholder.
YOUR TASK:   Build the full prompt. This is your capstone exercise.
             There's no single right answer — but your output should be
             NOTICEABLY better than the broken version.

✏️  EDIT BOTH VARIABLES BELOW: YOUR_SYSTEM_PROMPT and YOUR_USER_PROMPT
"""

# ── User input (arrives from the app) ────────────────────────────────────────
USER_REQUEST = {
    "name": "Arjun",
    "destination": "Spiti Valley",
    "duration": "8 days",
    "travelers": "solo",
    "budget": "₹60,000 total",
    "travel_style": "adventure + photography",
    "fitness": "moderately fit, no altitude sickness history",
    "past_trips": ["Leh-Ladakh", "Coorg", "Hampi"],
    "constraints": "no flights — wants to travel by road",
    "interests": ["astrophotography", "Buddhist monasteries", "local homestays"],
}

# ── Broken version (bare bones, no structure) ─────────────────────────────────
BROKEN_SYSTEM = "You are a travel planner."
BROKEN_USER = f"Plan a trip for this user: {USER_REQUEST}"

# ── Your fixed version ────────────────────────────────────────────────────────
# HINT: Combine everything:
#   SYSTEM PROMPT → strong persona (adventure travel expert with Himalayan knowledge)
#   USER PROMPT  → inject user profile, ask for day-by-day plan, JSON or structured output,
#                  chain-of-thought reasoning, AND a self-evaluation rubric at the end
#                  (e.g., "After the plan, rate yourself 1-5 on: completeness,
#                  personalisation, safety, and practicality. Explain each score.")

YOUR_SYSTEM_PROMPT = """
You are a travel planner.
"""

YOUR_USER_PROMPT = f"""
Plan a trip for this user: {USER_REQUEST}
"""

# ── Metadata ─────────────────────────────────────────────────────────────────
EXERCISE_META = {
    "id": 8,
    "title": "Rubric-Based Prompting",
    "concept": "Rubric-Based Prompting (Capstone)",
    "story": "This is it — the full TripCraft flagship planner. Use every technique you've learned.",
    "hint": "System persona + user context + CoT reasoning + structured output + self-evaluation rubric.",
    "expected_signals": ["Day", "homestay", "monastery", "astrophotography", "altitude", "score", "rating"],
    "is_capstone": True,
}

# ── DO NOT EDIT BELOW THIS LINE ─────────────────────────────────────────────
import re
from llm_config import HumanMessage, SystemMessage, evaluate_with_llm

def run(llm):
    broken_result = llm.invoke([
        SystemMessage(content=BROKEN_SYSTEM),
        HumanMessage(content=BROKEN_USER),
    ]).content

    your_result = llm.invoke([
        SystemMessage(content=YOUR_SYSTEM_PROMPT),
        HumanMessage(content=YOUR_USER_PROMPT),
    ]).content

    return {
        "broken": {"prompt": f"[SYSTEM]\n{BROKEN_SYSTEM}\n\n[USER]\n{BROKEN_USER}", "output": broken_result},
        "yours": {"prompt": f"[SYSTEM]\n{YOUR_SYSTEM_PROMPT}\n\n[USER]\n{YOUR_USER_PROMPT}", "output": your_result},
    }

def evaluate(llm, result):
    output = result["yours"]["output"]

    # Deterministic check: does the output contain a self-evaluation rubric?
    rubric_pattern = re.compile(
        r'(score|rating|rubric|\d\s*/\s*5|out of 5|evaluate|assessment)',
        re.IGNORECASE
    )
    has_self_eval = bool(rubric_pattern.search(output))

    llm_eval = evaluate_with_llm(llm, output, [
        {
            "name": "Personalization to Arjun",
            "description": "Does the plan reflect Arjun's specific interests (astrophotography, monasteries, homestays) and constraints (road travel, solo)?",
        },
        {
            "name": "Day-by-Day Structure",
            "description": "Is the itinerary broken into clear daily plans with logical routing through Spiti Valley?",
        },
        {
            "name": "Safety & Practicality",
            "description": "Does it address altitude acclimatization, road conditions, and other Himalayan safety considerations?",
        },
        {
            "name": "Self-Evaluation Rubric",
            "description": "Does the output end with a self-scored rubric (e.g. 'Completeness: 4/5') that evaluates the plan on multiple dimensions with justification?",
        },
    ])

    # Boost overall if self-eval is present (deterministic confirmation)
    overall = llm_eval["overall"]
    if has_self_eval:
        overall = min(100, overall + 5)

    return {
        "type": "hybrid",
        "overall": overall,
        "checks": {
            "Contains self-evaluation rubric": has_self_eval,
        },
        "llm_criteria": llm_eval["criteria"],
    }
