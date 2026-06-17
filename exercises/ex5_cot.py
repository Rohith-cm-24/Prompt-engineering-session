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
Create a detailed budget breakdown for this trip. Think step by step.

TRIP DETAILS:
{trip_details}

Follow these steps in order:

Step 1 — Identify all cost categories:
List every category of expense for this trip (accommodation, food, local transport, activities, shopping buffer, emergencies).

Step 2 — Reason through each category:
For each category, explain your estimate logic. Example: "Accommodation: mid-range heritage hotel in Rajasthan averages ₹2,500/night × 6 nights = ₹15,000"

Step 3 — Allocate the budget:
Assign a ₹ amount to each category based on your reasoning above.

Step 4 — Verify the total:
Sum all categories. If it exceeds the total budget, explain which categories to trim and by how much.

Step 5 — Final summary table:
Present a clean table: Category | Estimated Cost (₹) | % of Budget

Total must not exceed the stated budget.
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
import re
from llm_config import HumanMessage, evaluate_with_llm

def run(llm):
    broken_result = llm.invoke([HumanMessage(content=BROKEN_PROMPT.format(trip_details=TRIP_DETAILS))]).content
    your_result = llm.invoke([HumanMessage(content=YOUR_PROMPT.format(trip_details=TRIP_DETAILS))]).content
    return {
        "broken": {"prompt": BROKEN_PROMPT, "output": broken_result},
        "yours": {"prompt": YOUR_PROMPT, "output": your_result},
    }

def evaluate(llm, result):
    output = result["yours"]["output"]

    # ── Deterministic checks ──────────────────────────────────────────────────
    # 1. Reasoning step detection: does output contain explicit step markers?
    step_pattern = re.compile(
        r'(step\s+\d|^\s*\d+[\.\)]\s|\bbecause\b|\bsince\b|\btherefore\b|reasoning)',
        re.IGNORECASE | re.MULTILINE
    )
    has_steps = bool(step_pattern.search(output))

    # 2. Budget categories: does it cover main travel cost buckets?
    categories = ["accommodation", "food", "transport", "hotel", "meal", "flight"]
    categories_found = [c for c in categories if c.lower() in output.lower()]
    has_categories = len(categories_found) >= 3

    # 3. Total budget mentioned near expected range (₹70,000–₹90,000)
    numbers = re.findall(r'[\d,]+', output.replace(" ", ""))
    numeric_vals = []
    for n in numbers:
        try:
            numeric_vals.append(int(n.replace(",", "")))
        except ValueError:
            pass
    budget_in_range = any(60000 <= v <= 100000 for v in numeric_vals)

    deterministic_score = sum([has_steps, has_categories, budget_in_range]) / 3 * 100

    # ── LLM-as-judge for reasoning quality ───────────────────────────────────
    llm_eval = evaluate_with_llm(llm, output, [
        {
            "name": "Step-by-Step Reasoning",
            "description": "Does the output show explicit reasoning steps before giving final numbers?",
        },
        {
            "name": "Category Coverage",
            "description": "Does it break down all major cost categories (accommodation, food, transport, activities)?",
        },
        {
            "name": "Mathematical Transparency",
            "description": "Does it show how each number is calculated (e.g. ₹X × N days = ₹Y)?",
        },
    ])

    overall = round(deterministic_score * 0.4 + llm_eval["overall"] * 0.6)

    return {
        "type": "hybrid",
        "overall": overall,
        "checks": {
            "Has reasoning steps": has_steps,
            "Covers 3+ cost categories": has_categories,
            "Budget total in expected range": budget_in_range,
        },
        "llm_criteria": llm_eval["criteria"],
    }
