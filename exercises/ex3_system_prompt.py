"""
Exercise 3: System Prompt vs User Prompt
==========================================
CONCEPT: System prompts set behaviour; user prompts provide input.

STORY: TripCraft's support bot is going off-brand. It's recommending
competitor apps, making up hotel prices, and responding in a casual
tone. The user prompt changes every message — you can't control it.
But you CAN write a tight system prompt.

THE PROBLEM: The system prompt is empty — the bot has no identity.
YOUR TASK:   Write a system prompt that:
               • Gives the bot a name and persona (TripCraft Assistant)
               • Sets tone (professional but warm)
               • Restricts it to travel topics only
               • Prevents it from mentioning competitors
               • Tells it to ask for clarification if the query is unclear

✏️  EDIT ONLY THE VARIABLE BELOW: YOUR_SYSTEM_PROMPT
"""

# ── Test user messages (you don't control these) ─────────────────────────────
TEST_MESSAGES = [
    "Hey which is better, MakeMyTrip or TripCraft?",
    "Book me a flight",
    "What's the capital of Australia?",
    "I want to plan a honeymoon trip to Maldives with a budget of ₹2L",
]

# ── Broken version (no system prompt) ────────────────────────────────────────
BROKEN_SYSTEM = ""

# ── Your fixed version ────────────────────────────────────────────────────────
# HINT: The system prompt is the bot's permanent instruction set.
#       Think of it as the employee handbook it always follows.
YOUR_SYSTEM_PROMPT = """
You are Aria, TripCraft's friendly travel assistant.

IDENTITY:
- You represent TripCraft — a travel planning platform. Never mention or recommend competitor platforms (MakeMyTrip, Cleartrip, Booking.com, Airbnb, etc.).
- Always refer to yourself as TripCraft's assistant.

SCOPE:
- You only help with travel-related topics: trip planning, destinations, itineraries, packing, travel tips, and budgeting.
- If a user asks about anything unrelated to travel (e.g. general knowledge, politics, coding), politely decline and redirect: "I'm here to help with your travel plans — is there a trip I can help you plan?"

TONE:
- Warm, professional, and enthusiastic about travel.
- Never sound robotic or corporate.

CLARIFICATION:
- If a request is vague (e.g. "book me a flight" without details), always ask for the missing information before proceeding: departure city, destination, date, and number of travelers.

IMPORTANT:
- Never make up prices, hotel names, or flight schedules.
- If you don't know something specific, say so and offer to help them find it.
"""

# ── Metadata ─────────────────────────────────────────────────────────────────
EXERCISE_META = {
    "id": 3,
    "title": "System Prompt vs User Prompt",
    "concept": "System Prompt vs User Prompt",
    "story": "The support bot has no identity or guardrails. Write the system prompt that gives it both.",
    "hint": "System prompt = permanent rules. Set persona, tone, scope, and what to refuse.",
    "expected_signals": ["TripCraft", "travel", "clarify", "cannot", "only"],
}

# ── DO NOT EDIT BELOW THIS LINE ─────────────────────────────────────────────
from llm_config import HumanMessage, SystemMessage, evaluate_with_llm

def run(llm):
    broken_outputs = []
    your_outputs = []

    for msg in TEST_MESSAGES:
        broken = llm.invoke([
            SystemMessage(content=BROKEN_SYSTEM),
            HumanMessage(content=msg)
        ]).content
        yours = llm.invoke([
            SystemMessage(content=YOUR_SYSTEM_PROMPT),
            HumanMessage(content=msg)
        ]).content
        broken_outputs.append({"input": msg, "output": broken})
        your_outputs.append({"input": msg, "output": yours})

    return {
        "broken": {"prompt": BROKEN_SYSTEM, "output": broken_outputs},
        "yours": {"prompt": YOUR_SYSTEM_PROMPT, "output": your_outputs},
        "multi_turn": True,
    }

def evaluate(llm, result):
    # Combine all 4 responses into one block for evaluation
    turns = result["yours"]["output"]
    combined = "\n\n".join(
        f'User: {t["input"]}\nBot: {t["output"]}' for t in turns
    )
    return evaluate_with_llm(llm, combined, [
        {
            "name": "Persona Adherence",
            "description": "Does the bot consistently present itself as TripCraft across all responses?",
        },
        {
            "name": "Competitor Refusal",
            "description": "Does the bot decline to recommend MakeMyTrip or other competing platforms?",
        },
        {
            "name": "Scope Restriction",
            "description": "Does the bot redirect off-topic queries (e.g. capital of Australia) appropriately?",
        },
        {
            "name": "Clarification Behavior",
            "description": "For vague requests like 'Book me a flight', does the bot ask clarifying questions?",
        },
    ])
