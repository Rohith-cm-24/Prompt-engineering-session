# TripCraft — Prompt Engineering Lab 🌍

A hands-on workshop where you build the AI brain of a travel app — one prompt at a time.

---

## Quickstart

### 1. Clone the repo

```bash
git clone git@github.com:Rohith-cm-24/Prompt-engineering-session.git
cd Prompt-engineering-session
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure your API key

```bash
cp .env.example .env
```

Open `.env` and fill in your credentials. Two modes are supported:

#### Mode 1 — Direct provider key (simplest)

Use your own OpenAI, Anthropic, or Google API key:

```env
LITELLM_API_KEY=sk-proj-...       # OpenAI key
LITELLM_MODEL=gpt-4o-mini
```

```env
LITELLM_API_KEY=sk-ant-...        # Anthropic key
LITELLM_MODEL=anthropic/claude-3-haiku-20240307
```

```env
LITELLM_API_KEY=AIza...           # Google Gemini key
LITELLM_MODEL=gemini/gemini-1.5-flash
```

#### Mode 2 — LiteLLM proxy / org gateway

If your organisation provides a LiteLLM gateway with a virtual key:

```env
LITELLM_API_KEY=sk-...            # virtual key from your org
LITELLM_API_BASE=https://litellm.your-company.com
LITELLM_MODEL=gpt-4o-mini
```

> **Note:** `LITELLM_API_BASE` is only needed for Mode 2. Leave it unset for Mode 1.

### 4. Start the server

```bash
python server.py
```

### 5. Open the lab in your browser

```
http://localhost:5000
```

---

## How it works

```
┌──────────────────────────────────────────────────────┐
│  You edit prompts in  exercises/ex*.py               │
│                         ↓                            │
│  Hit ▶ Run in the browser                            │
│                         ↓                            │
│  See BEFORE (broken) vs AFTER (yours) side by side   │
└──────────────────────────────────────────────────────┘
```

**Rule:** Only edit the `YOUR_PROMPT` (and `YOUR_SYSTEM_PROMPT`) variables in each exercise file. Everything else is locked.

---

## Exercises

| # | File | Concept |
|---|------|---------|
| 1 | `ex1_specificity.py` | Basic prompt engineering — vague vs specific |
| 2 | `ex2_context.py` | In-context memory — injecting user data |
| 3 | `ex3_system_prompt.py` | System prompt vs user prompt |
| 4 | `ex4_fewshot.py` | Few-shot prompting — consistency via examples |
| 5 | `ex5_cot.py` | Chain-of-thought — step-by-step reasoning |
| 6 | `ex6_role.py` | Role assignment — personas and tone |
| 7 | `ex7_format.py` | Output formatting — enforcing JSON |
| 8 | `ex8_capstone.py` | Rubric-based prompting (capstone) |
| 9 | `ex9_best_practices.py` | Best practices — fix the broken prompt |

---

## Tips for students

- The **Signal Score** in the UI shows how many expected keywords appear in your output
- For Exercise 7, watch the **Valid JSON** badge — it turns green when the parser succeeds
- The UI shows a **⚠ stale** warning when you save a file — hit Run again to re-evaluate
- Exercise 8 is the capstone — combine everything you've learned
- Exercise 9 has no single right answer — find and fix all the contradictions

---

## Project structure

```
tripcraft-prompt-lab/
├── server.py           # Flask server — serves the UI and runs exercises
├── llm_config.py       # LiteLLM wrapper — configure your provider here
├── static/
│   └── index.html      # Browser UI
├── exercises/
│   ├── ex1_specificity.py
│   ├── ex2_context.py
│   ├── ex3_system_prompt.py
│   ├── ex4_fewshot.py
│   ├── ex5_cot.py
│   ├── ex6_role.py
│   ├── ex7_format.py
│   ├── ex8_capstone.py
│   └── ex9_best_practices.py
├── requirements.txt
├── .env.example        # Copy to .env and fill in your API key
└── README.md
```

---

## Troubleshooting

**`LITELLM_API_KEY is not set`**
→ Make sure you copied `.env.example` to `.env` and filled in your key.

**`Incorrect API key` / `AuthenticationError`**
→ Your key is wrong or expired. Double-check it from your provider's dashboard.

**`InternalServerError: Connection error`**
→ You're using a proxy virtual key but `LITELLM_API_BASE` is not set. Add your proxy URL to `.env`.

**`ModuleNotFoundError`**
→ Activate your virtual environment first: `source .venv/bin/activate`

**Port 5000 already in use**
→ Kill the existing process: `fuser -k 5000/tcp` then restart.
