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
# YOUR_PROMPT = """
# Give me a travel itinerary.
# """

YOUR_PROMPT = """
Create a 5-day travel itinerary for a solo traveler visiting Kyoto, Japan in April.
Total budget: ₹1,20,000. The traveler loves temples, traditional food, and street photography.

For each day provide:
- Morning (specific place name + what to do there)
- Afternoon (specific place name + activity)
- Evening (activity + one restaurant recommendation with dish to try)
- Estimated spend for the day in ₹

Additional requirements:
- Day 1: arrival + orientation walk
- Include at least one day trip outside central Kyoto
- Flag any places that need advance booking

Format: one section per day, using "Day 1:", "Day 2:", etc. as headers.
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
            "name": "Destination & Duration",
            "description": "Does the output name a specific city/destination and mention how many days?",
        },
        {
            "name": "Daily Structure",
            "description": "Is the itinerary organized by day with morning, afternoon, and evening activities?",
        },
        {
            "name": "Actionability",
            "description": "Could a real traveler follow this — are places, timings, and logistics concrete?",
        },
        {
            "name": "Detail & Specificity",
            "description": "Does it include specific landmark names, restaurant names, or estimated costs?",
        },
    ])
