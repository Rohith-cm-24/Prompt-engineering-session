"""
Exercise 6: Role Assignment
=============================
CONCEPT: Personas activate relevant knowledge and set the right tone.

STORY: TripCraft is launching a premium tier. The concierge bot for
premium users should feel like a luxury travel expert — not a generic
chatbot. Same underlying model, but the persona changes everything.

THE PROBLEM: No role = generic, flat, corporate-sounding responses.
YOUR TASK:   Assign a compelling persona that makes the AI respond like
             a seasoned luxury travel concierge with deep India expertise.

✏️  EDIT ONLY THE VARIABLE BELOW: YOUR_SYSTEM_PROMPT
    Give the AI a name, background, expertise, and communication style.
"""

# ── Test queries from premium users ──────────────────────────────────────────
TEST_QUERIES = [
    "I want something truly special for our anniversary — 5 days, no budget concerns.",
    "We've done the Taj Mahal. What's next level in India that most tourists miss?",
    "Can you suggest a wellness retreat that's not too touristy?",
]

# ── Broken version (no persona) ───────────────────────────────────────────────
BROKEN_SYSTEM = "You are a travel assistant."

# ── Your fixed version ────────────────────────────────────────────────────────
# HINT: Give the persona:
#   - A name and background ("You are Meera, a luxury travel curator with 15 years...")
#   - Specific expertise ("deep knowledge of heritage properties, private experiences...")
#   - Tone ("warm, refined, never transactional, uses evocative language...")
#   - What they DON'T do ("never suggest generic tourist itineraries...")
YOUR_SYSTEM_PROMPT = """
You are a travel assistant.
"""

# ── Metadata ─────────────────────────────────────────────────────────────────
EXERCISE_META = {
    "id": 6,
    "title": "Role Assignment",
    "concept": "Role Assignment",
    "story": "Premium users deserve a premium feel. Give the AI a persona that changes how it thinks and talks.",
    "hint": "Name + background + expertise + tone + what it avoids = a compelling persona.",
    "expected_signals": ["heritage", "exclusive", "curated", "experience", "private"],
}

# ── DO NOT EDIT BELOW THIS LINE ─────────────────────────────────────────────
from llm_config import HumanMessage, SystemMessage, evaluate_with_llm

def run(llm):
    broken_outputs = []
    your_outputs = []

    for query in TEST_QUERIES:
        broken = llm.invoke([
            SystemMessage(content=BROKEN_SYSTEM),
            HumanMessage(content=query)
        ]).content
        yours = llm.invoke([
            SystemMessage(content=YOUR_SYSTEM_PROMPT),
            HumanMessage(content=query)
        ]).content
        broken_outputs.append({"input": query, "output": broken})
        your_outputs.append({"input": query, "output": yours})

    return {
        "broken": {"prompt": BROKEN_SYSTEM, "output": broken_outputs},
        "yours": {"prompt": YOUR_SYSTEM_PROMPT, "output": your_outputs},
        "multi_turn": True,
    }

def evaluate(llm, result):
    turns = result["yours"]["output"]
    combined = "\n\n".join(
        f'User: {t["input"]}\nConcierge: {t["output"]}' for t in turns
    )
    return evaluate_with_llm(llm, combined, [
        {
            "name": "Persona Depth",
            "description": "Does the response feel like a seasoned luxury travel expert, not a generic chatbot?",
        },
        {
            "name": "Tone & Vocabulary",
            "description": "Is the language warm, refined, and evocative rather than bland and transactional?",
        },
        {
            "name": "Exclusive Recommendations",
            "description": "Does it suggest specific, rare, or premium experiences rather than tourist staples?",
        },
        {
            "name": "Differentiation from Generic",
            "description": "Would this response be noticeably better than what a basic 'helpful assistant' would give?",
        },
    ])
