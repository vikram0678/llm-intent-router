import json
import re
# from openai import OpenAI
from groq import Groq
from app.prompts import CLASSIFIER_PROMPT

client = Groq()  # reads GROQ_API_KEY automatically



def classify_intent(message: str) -> dict:
    """
    Calls the LLM with a short classifier prompt.
    Returns: {"intent": str, "confidence": float}
    Falls back to {"intent": "unclear", "confidence": 0.0} on any error.
    """
    fallback = {"intent": "unclear", "confidence": 0.0}

    try:
        response = client.chat.completions.create(
            # model="gpt-3.5-turbo",          # cheap + fast for classification
            model="llama-3.3-70b-versatile",
            temperature=0,                   # deterministic output
            max_tokens=60,
            messages=[
                {"role": "system", "content": CLASSIFIER_PROMPT},
                {"role": "user",   "content": message},
            ],
        )

        raw = response.choices[0].message.content.strip()
        result = _parse_json_safe(raw)
        return result if result else fallback

    except Exception as e:
        print(f"[classifier] API error: {e}")
        return fallback


# ── helpers 

def _parse_json_safe(raw: str) -> dict | None:
    """
    Tries to parse a JSON object from the LLM response.
    Handles cases where the model wraps it in markdown fences.
    Returns None if parsing fails.
    """
    # Strip markdown fences like ```json ... ```
    cleaned = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        # Last-ditch: try to extract the first {...} block
        match = re.search(r"\{.*?\}", cleaned, re.DOTALL)
        if not match:
            return None
        try:
            data = json.loads(match.group())
        except json.JSONDecodeError:
            return None

    # Validate schema
    valid_intents = {"code", "data", "writing", "career", "unclear"}
    intent = str(data.get("intent", "unclear")).lower()
    confidence = float(data.get("confidence", 0.0))

    if intent not in valid_intents:
        intent = "unclear"
        confidence = 0.0

    # Clamp confidence to [0.0, 1.0]
    confidence = max(0.0, min(1.0, confidence))

    return {"intent": intent, "confidence": round(confidence, 4)}
