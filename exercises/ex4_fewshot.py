"""
Exercise 4: Few-Shot Prompting
================================
CONCEPT: Examples are your reliability lever for consistent output.

STORY: TripCraft needs to auto-tag user reviews as Positive / Neutral / Negative.
But the zero-shot classifier is wildly inconsistent — it sometimes returns
"Generally positive with caveats" or "Mixed sentiments detected". Downstream
code breaks because it expects exactly one of three labels.

THE PROBLEM: No examples = inconsistent label format.
YOUR TASK:   Add few-shot examples to force the model to return
             ONLY "Positive", "Neutral", or "Negative" — nothing else.

✏️  EDIT ONLY THE VARIABLE BELOW: YOUR_PROMPT
    (use {review} as the placeholder for the actual review text)
"""

# ── Test reviews ─────────────────────────────────────────────────────────────
TEST_REVIEWS = [
    "The hotel was okay I guess, not great but not terrible.",
    "WORST TRIP OF MY LIFE. Everything went wrong.",
    "Honestly not bad for the price, would book again.",
    "The rooms were clean but the staff was incredibly rude.",
    "Absolutely magical experience, exceeded every expectation!",
]

# ── Broken version (zero-shot, inconsistent labels) ──────────────────────────
BROKEN_PROMPT = "Classify the sentiment of this review: {review}"

# ── Your fixed version ────────────────────────────────────────────────────────
# HINT: Show the model exactly 3-5 labelled examples before the real input.
#       Format: Review: "..." → Label: Positive/Neutral/Negative
#       End with the actual review using {review} placeholder.
YOUR_PROMPT = """
Classify the sentiment of this review: {review}
"""

# ── Metadata ─────────────────────────────────────────────────────────────────
EXERCISE_META = {
    "id": 4,
    "title": "Few-Shot Prompting",
    "concept": "Zero-Shot & Few-Shot Prompting",
    "story": "The review classifier returns unpredictable labels. Add examples to lock the output format.",
    "hint": "Give 3–5 examples of Review → Label before the actual input. The model will follow the pattern.",
    "expected_signals": ["Positive", "Neutral", "Negative"],
}

# ── DO NOT EDIT BELOW THIS LINE ─────────────────────────────────────────────
from llm_config import HumanMessage

def run(llm):
    broken_outputs = []
    your_outputs = []

    for review in TEST_REVIEWS:
        broken = llm.invoke([HumanMessage(content=BROKEN_PROMPT.format(review=review))]).content.strip()
        yours = llm.invoke([HumanMessage(content=YOUR_PROMPT.format(review=review))]).content.strip()
        broken_outputs.append({"input": review, "output": broken})
        your_outputs.append({"input": review, "output": yours})

    return {
        "broken": {"prompt": BROKEN_PROMPT, "output": broken_outputs},
        "yours": {"prompt": YOUR_PROMPT, "output": your_outputs},
        "multi_turn": True,
    }
