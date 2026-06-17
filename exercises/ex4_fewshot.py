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
YOUR_PROMPT = """Classify the sentiment of the following travel review.
Respond with ONLY one word — exactly one of: Positive, Neutral, or Negative. No other text.

Examples:
Review: "Absolutely loved every moment, would go back in a heartbeat!"
Label: Positive

Review: "The place was fine. Nothing special, nothing terrible."
Label: Neutral

Review: "Completely ruined our trip. Dirty rooms and rude staff."
Label: Negative

Review: "The location was great but food was just okay."
Label: Neutral

Review: "Hidden gem! Exceeded all expectations, highly recommend."
Label: Positive

Now classify this review:
Review: "{review}"
Label:"""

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

# Ground-truth labels for the 5 test reviews
_EXPECTED_LABELS = ["Neutral", "Negative", "Positive", "Negative", "Positive"]
_VALID_LABELS = {"Positive", "Neutral", "Negative"}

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

def evaluate(llm, result):
    outputs = result["yours"]["output"]
    details = []
    format_correct = 0
    label_correct = 0

    for i, item in enumerate(outputs):
        raw = item["output"].strip()
        # Extract the first word/line — few-shot should produce a single label
        label = raw.split("\n")[0].split(":")[0].strip().strip(".,")
        expected = _EXPECTED_LABELS[i] if i < len(_EXPECTED_LABELS) else None

        is_valid_format = label in _VALID_LABELS
        is_correct_label = is_valid_format and label == expected

        if is_valid_format:
            format_correct += 1
        if is_correct_label:
            label_correct += 1

        details.append({
            "input": item["input"][:60] + "…",
            "output": raw[:40],
            "extracted_label": label,
            "expected": expected,
            "format_ok": is_valid_format,
            "correct": is_correct_label,
        })

    n = len(outputs)
    format_score = round(format_correct / n * 100) if n else 0
    accuracy_score = round(label_correct / n * 100) if n else 0
    # Weight: 60% format (goal of the exercise) + 40% accuracy
    overall = round(format_score * 0.6 + accuracy_score * 0.4)

    return {
        "type": "exact_match",
        "overall": overall,
        "format_score": format_score,
        "accuracy_score": accuracy_score,
        "details": details,
    }
