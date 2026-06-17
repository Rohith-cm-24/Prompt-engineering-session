"""
Exercise 2: In-Context Memory
==============================
CONCEPT: Learnt Memory vs In-Context Memory

STORY: TripCraft has user profile data — past trips, preferences, budget.
But the AI keeps ignoring it and giving generic suggestions. Why?
Because nobody's putting that data INTO the prompt.

THE PROBLEM: The prompt doesn't include user context.
YOUR TASK:   Inject the USER_PROFILE dict into the prompt so the AI
             uses it to give personalised recommendations.

✏️  EDIT ONLY THE VARIABLE BELOW: YOUR_PROMPT
"""

# ── User data available from our database ───────────────────────────────────
USER_PROFILE = {
    "name": "Priya",
    "past_trips": ["Goa", "Coorg", "Pondicherry"],
    "budget": "mid-range (₹3000-5000/day)",
    "travel_style": "prefers offbeat places over tourist hotspots",
    "dietary": "vegetarian",
    "dislikes": ["crowded beaches", "long bus rides"],
}

DESTINATION = "Kerala"

# ── Broken version (ignores user profile entirely) ───────────────────────────
BROKEN_PROMPT = f"Recommend things to do in {DESTINATION}."

# ── Your fixed version ───────────────────────────────────────────────────────
# HINT: Format the USER_PROFILE into the prompt. The model only knows
#       what you tell it. It has NO memory of the user from other sessions.
YOUR_PROMPT = f"""
You are a travel advisor helping a specific user plan their trip.

USER PROFILE:
- Name: {USER_PROFILE['name']}
- Past trips: {', '.join(USER_PROFILE['past_trips'])} (avoid repeating similar experiences)
- Budget: {USER_PROFILE['budget']}
- Travel style: {USER_PROFILE['travel_style']}
- Dietary preference: {USER_PROFILE['dietary']} (strict — all food recommendations must be vegetarian)
- Dislikes: {', '.join(USER_PROFILE['dislikes'])}

TASK:
Recommend 5 things to do in {DESTINATION} specifically tailored to {USER_PROFILE['name']}'s profile above.
For each recommendation:
1. Name the place/activity
2. Explain in one sentence why it suits HER specifically (reference her profile)
3. Estimate daily cost in ₹

Do NOT recommend crowded beaches or activities requiring long bus rides.
"""

# ── Metadata ─────────────────────────────────────────────────────────────────
EXERCISE_META = {
    "id": 2,
    "title": "In-Context Memory",
    "concept": "Learnt Memory vs In-Context Memory",
    "story": "Priya's profile is in our database. The AI ignores it because we never pass it in. Fix that.",
    "hint": "Paste the user profile data into the prompt. The model has zero memory between calls.",
    "expected_signals": ["Priya", "vegetarian", "offbeat", "budget"],
}

# ── DO NOT EDIT BELOW THIS LINE ─────────────────────────────────────────────
from llm_config import HumanMessage, evaluate_with_llm

def run(llm):
    broken_result = llm.invoke([HumanMessage(content=BROKEN_PROMPT)]).content
    your_result = llm.invoke([HumanMessage(content=YOUR_PROMPT)]).content
    return {
        "broken": {"prompt": BROKEN_PROMPT, "output": broken_result},
        "yours": {"prompt": YOUR_PROMPT, "output": your_result},
    }

def evaluate(llm, result):
    output = result["yours"]["output"]
    return evaluate_with_llm(llm, output, [
        {
            "name": "Personalization",
            "description": "Does the output address Priya by name or reference her personal travel history?",
        },
        {
            "name": "Context Usage",
            "description": "Does it incorporate her profile data — budget, offbeat preference, and past trips?",
        },
        {
            "name": "Dietary Respect",
            "description": "Are all recommendations vegetarian-friendly with no meat suggestions?",
        },
        {
            "name": "Avoids Generic Advice",
            "description": "Does it avoid crowded tourist hotspots and long bus rides she explicitly dislikes?",
        },
    ])
