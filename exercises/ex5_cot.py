"""
Exercise 5: Chain-of-Thought Prompting
========================================
CONCEPT: Step-by-step reasoning improves accuracy and transparency.

STORY: TripCraft has a budget planner. Users input their total budget
and trip details — and the AI should break it down per category.
But right now it just spits out numbers with no reasoning, and they're
often wrong. A ₹50,000 budget shouldn't have ₹40,000 going to food.

THE PROBLEM: No reasoning = opaque and often incorrect calculations.
YOUR TASK:   Add chain-of-thought instructions so the model shows its
             reasoning BEFORE giving the final breakdown.

✏️  EDIT ONLY THE VARIABLE BELOW: YOUR_PROMPT
    (use the {trip_details} placeholder)
"""

# ── Sample trip details ───────────────────────────────────────────────────────
TRIP_DETAILS = """
- Destination: Rajasthan (Jaipur + Jodhpur + Udaipur)
- Duration: 7 days
- Travelers: 2 adults
- Total budget: ₹80,000
- Travel style: mid-range, mix of heritage hotels and local food
- Getting there: flying from Bangalore (round trip already booked separately)
"""

# ── Broken version (no reasoning, just jumps to numbers) ─────────────────────
BROKEN_PROMPT = "Create a budget breakdown for this trip: {trip_details}"

# ── Your fixed version ────────────────────────────────────────────────────────
# HINT: Tell the model to think step by step. Ask it to:
#       1. List all budget categories first
#       2. Estimate cost rationale for each
#       3. Then give the final ₹ allocation
#       This forces it to reason before committing to numbers.
YOUR_PROMPT = """
Create a budget breakdown for this trip: {trip_details}
"""

# ── Metadata ─────────────────────────────────────────────────────────────────
EXERCISE_META = {
    "id": 5,
    "title": "Chain-of-Thought",
    "concept": "Chain-of-Thought Prompting",
    "story": "The budget planner gives nonsense numbers. Make it show its reasoning before the final answer.",
    "hint": "Use 'think step by step', or explicitly list the reasoning steps you want it to follow.",
    "expected_signals": ["step", "because", "total", "₹", "accommodation", "food", "transport"],
}

# ── DO NOT EDIT BELOW THIS LINE ─────────────────────────────────────────────
from llm_config import HumanMessage

def run(llm):
    broken_result = llm.invoke([HumanMessage(content=BROKEN_PROMPT.format(trip_details=TRIP_DETAILS))]).content
    your_result = llm.invoke([HumanMessage(content=YOUR_PROMPT.format(trip_details=TRIP_DETAILS))]).content
    return {
        "broken": {"prompt": BROKEN_PROMPT, "output": broken_result},
        "yours": {"prompt": YOUR_PROMPT, "output": your_result},
    }
