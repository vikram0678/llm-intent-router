# LLM Intent Router 🚦

> A smart AI service that reads your message, figures out what you need, and sends it to the right expert — code, data, writing, or career.

Most AI apps use one big prompt for everything — which gives average results for every topic. This project solves that by first **detecting what the user needs**, then routing the request to a **focused expert AI** built specifically for that task.

It uses two lightweight LLM calls: one fast call to classify the intent, and one focused call to generate a high-quality expert response. Every request is automatically logged to a file so you have a full record of what happened and why.

Built with **Python + Groq API + Docker** — no model training, no GPU, no complex setup. Just clone, add your API key, and run.

---

## What It Does

```
You type a message
        │
        ▼
Step 1 — Classifier LLM call
        Detects intent → { "intent": "code", "confidence": 0.99 }
        │
        ▼
Step 2 — Router picks the right expert
        Calls LLM again with the expert system prompt
        │
        ▼
Expert answer printed + saved to route_log.jsonl
```

No model training. No GPU. Just **two Groq API calls** per message.

---

## Project Structure

```
llm-intent-router/
├── app/
│   ├── main.py           # Entry point — runs CLI and test mode
│   ├── classifier.py     # classify_intent() — detects what user needs
│   ├── router.py         # route_and_respond() — picks expert and answers
│   ├── prompts.py        # All expert system prompts stored here
│   └── logger.py         # Saves every request to route_log.jsonl
├── tests/
│   └── test_messages.py  # Unit tests (no API key needed)
├── route_log.jsonl        # Auto-generated log file
├── .env.example           # Template for environment variables
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Setup

### Step 1 — Clone the repo

```bash
git clone https://github.com/vikram0678/llm-intent-router.git
cd llm-intent-router
```

### Step 2 — Add your API key

```bash
cp .env.example .env
```

Open `.env` and add your Groq API key:

```
GROQ_API_KEY=your_groq_key_here
```

Get a free key at: https://console.groq.com

### Step 3 — Build Docker

```bash
docker-compose up --build
```

Wait until you see:
```
✔ Container llm_intent_router-app-1 Created
```

---

## Running the App

Open a **new terminal** in the same folder and choose a mode:

```bash
# Mode 1 — Interactive chat (you type messages one by one)
docker-compose run app python -m app.main

# Mode 2 — Auto test (runs all 15 test messages automatically)
docker-compose run app python -m app.main --test

# Mode 3 — Unit tests (checks code logic, no API key needed)
docker-compose run app pytest tests/ -v
```

---

## Interactive Chat — How to Test

Run this command:

```bash
docker-compose run app python -m app.main
```

You will see:

```
╔══════════════════════════════════════╗
║       LLM Intent Router  🚦          ║
║  Type a message, or 'quit' to exit   ║
║  Tip: prefix with @code / @data etc  ║
╚══════════════════════════════════════╝

You:
```

Now type any message and press Enter.

---

### Example 1 — Coding question

```
You: how do i sort a list in python?
```

```
════════════════════════════════════════════════════
📨  User       : how do i sort a list in python?
🔍  Intent     : code  |  Confidence: 0.99
🤖  Response   :
    def sort_list(lst):
        return sorted(lst)
📝  Logged to route_log.jsonl
```

✅ Detected → `code`

---

### Example 2 — Data question

```
You: what is the average of 10, 20, 30, 40?
```

```
════════════════════════════════════════════════════
📨  User       : what is the average of 10, 20, 30, 40?
🔍  Intent     : data  |  Confidence: 1.0
🤖  Response   :
    Sum = 100, Count = 4, Average = 25.
    A line plot would visualise this trend well.
📝  Logged to route_log.jsonl
```

✅ Detected → `data`

---

### Example 3 — Writing question

```
You: my paragraph sounds awkward can you help?
```

```
════════════════════════════════════════════════════
📨  User       : my paragraph sounds awkward can you help?
🔍  Intent     : writing  |  Confidence: 0.9
🤖  Response   :
    Please share the paragraph. I will identify
    specific issues like passive voice or filler words.
📝  Logged to route_log.jsonl
```

✅ Detected → `writing`

---

### Example 4 — Career question

```
You: how do i prepare for a job interview?
```

```
════════════════════════════════════════════════════
📨  User       : how do i prepare for a job interview?
🔍  Intent     : career  |  Confidence: 0.96
🤖  Response   :
    Is this a technical or behavioural interview?
    That will help me give targeted advice.
📝  Logged to route_log.jsonl
```

✅ Detected → `career`

---

### Example 5 — Vague message (unclear)

```
You: hey
```

```
════════════════════════════════════════════════════
📨  User       : hey
🔍  Intent     : unclear  |  Confidence: 0.1
🤖  Response   :
    Could you tell me what you need help with —
    coding, data analysis, writing, or career advice?
📝  Logged to route_log.jsonl
```

✅ Detected → `unclear` — asks a clarifying question instead of guessing

---

### Example 6 — Manual override with @

Skip the classifier and go directly to an expert:

```
You: @code fix this bug: for i in range(10) print(i)
```

```
════════════════════════════════════════════════════
📨  User       : @code fix this bug: for i in range(10) print(i)
[router] Manual override detected → routing to 'code'
🤖  Response   :
    Missing colon after for statement:
    for i in range(10):
        print(i)
📝  Logged to route_log.jsonl
```

✅ Bypasses classifier — routes directly to code expert

Other overrides you can use:

```
@data     what is the median of 12, 45, 23?
@writing  is this sentence too long?
@career   how do i negotiate my salary?
```

---

### Exit the chat

```
You: quit
```

---

## Expert Personas

| Intent    | Expert         | What It Does                                         |
|-----------|----------------|------------------------------------------------------|
| `code`    | Code Expert    | Production-quality code with error handling          |
| `data`    | Data Analyst   | Stats, distributions, visualization suggestions      |
| `writing` | Writing Coach  | Finds issues in your text — never rewrites for you   |
| `career`  | Career Advisor | Concrete actionable steps, asks clarifying questions |
| `unclear` | Clarifier      | Asks one question to figure out what you need        |

---

## Features

- ✅ Two-stage classify → respond pipeline
- ✅ Confidence threshold — below 0.7 treated as `unclear`
- ✅ Manual `@intent` override to skip classifier
- ✅ Graceful fallback when classifier returns broken JSON
- ✅ JSON Lines logging to `route_log.jsonl`
- ✅ Unit tests with fully mocked API calls

---

## Log Format

Every message is saved as one line in `route_log.jsonl`:

```json
{
  "timestamp":      "2026-03-18T06:35:10+00:00",
  "user_message":   "how do i sort a list in python?",
  "intent":         "code",
  "confidence":     0.99,
  "final_response": "def sort_list(lst): ..."
}
```

View your last 5 logs:

```bash
docker-compose run app python -c "
import json
lines = open('route_log.jsonl').readlines()
for line in lines[-5:]:
    d = json.loads(line)
    print('---')
    print(f'Message   : {d[\"user_message\"]}')
    print(f'Intent    : {d[\"intent\"]}')
    print(f'Confidence: {d[\"confidence\"]}')
"
```

---

## Environment Variables

| Variable       | Required | Default           | Description          |
|----------------|----------|-------------------|----------------------|
| `GROQ_API_KEY` | ✅ Yes   | —                 | Your Groq API key    |
| `LOG_FILE`     | No       | `route_log.jsonl` | Path to log file     |

---

## Using a Different Model or API Provider

This project uses **Groq** by default. You can switch to any other provider (OpenAI, Anthropic, etc.) by changing just **2 files**.

---

### Currently using — Groq (default)

Get your free Groq API key here: https://console.groq.com

Current models in use:
- `classifier.py` → `llama-3.1-8b-instant` (fast, cheap — for classification)
- `router.py` → `llama-3.3-70b-versatile` (better quality — for responses)

---

### Step 1 — Change the API key in `.env`

Open your `.env` file and replace the key:

```
# For Groq (current default)
GROQ_API_KEY=your_groq_key_here

# If switching to OpenAI — replace with this instead
OPENAI_API_KEY=your_openai_key_here
```

Get API keys from:
- **Groq** → https://console.groq.com
- **OpenAI** → https://platform.openai.com/api-keys

---

### Step 2 — Change the client and model in `classifier.py`

```python
# ── Current (Groq) ──────────────────────────────
from groq import Groq
client = Groq()                        # reads GROQ_API_KEY from .env
model  = "llama-3.1-8b-instant"       # Groq model name

# ── Switch to OpenAI ────────────────────────────
from openai import OpenAI
client = OpenAI()                      # reads OPENAI_API_KEY from .env
model  = "gpt-4o-mini"                # OpenAI model name
```

---

### Step 3 — Change the client and model in `router.py`

```python
# ── Current (Groq) ──────────────────────────────
from groq import Groq
client = Groq()                        # reads GROQ_API_KEY from .env
model  = "llama-3.3-70b-versatile"    # Groq model name

# ── Switch to OpenAI ────────────────────────────
from openai import OpenAI
client = OpenAI()                      # reads OPENAI_API_KEY from .env
model  = "gpt-4o"                     # OpenAI model name
```

---

### Step 4 — Install the new library (if switching provider)

```bash
# If switching to OpenAI
pip install openai

# Or update requirements.txt — replace:
groq>=0.9.0
# with:
openai>=1.0.0
```

---

### Quick Reference — Where to Change What

| What to change | Which file | What to edit |
|---|---|---|
| API key | `.env` | `GROQ_API_KEY` or `OPENAI_API_KEY` |
| Classifier model | `app/classifier.py` | `model=` on line 21 |
| Router model | `app/router.py` | `model=` on line 18 |
| Client library | `classifier.py` + `router.py` | `from groq import Groq` line |
| Package | `requirements.txt` | `groq>=0.9.0` line |

> **Note:** The rest of the code — prompts, logger, router logic, tests — does **not** need any changes when switching providers.

---

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `❌ GROQ_API_KEY not set` | Missing API key | Add key to `.env` file |
| `model_decommissioned` error | Old model name in code | Use `llama-3.3-70b-versatile` |
| `Intent: unclear` for obvious questions | Low confidence | Try rephrasing your message |
| No output at all | Container not running | Run `docker-compose up --build` first |

---

## Design Decisions

**Why two LLM calls?**
One cheap fast call classifies the intent (`llama-3.1-8b-instant`, 0 temperature, 60 tokens). One focused call generates the expert answer (`llama-3.3-70b-versatile`). This gives much better results than one big monolithic prompt.

**Why a confidence threshold?**
If the model is less than 70% confident, the message is genuinely ambiguous. We ask for clarification instead of guessing wrong.

**Why JSON Lines for logging?**
Each line is a complete standalone JSON object. The file can grow forever and be read line-by-line without loading everything into memory.