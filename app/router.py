from groq import Groq
from app.prompts import SYSTEM_PROMPTS

client = Groq()

# Confidence threshold — below this, treat as unclear
CONFIDENCE_THRESHOLD = 0.7


def route_and_respond(message: str, intent_obj: dict) -> str:
    """
    Selects the correct expert system prompt based on intent,
    then makes a second LLM call to generate the final response.

    Args:
        message    : original user message
        intent_obj : {"intent": str, "confidence": float}

    Returns:
        Final response string
    """
    intent     = intent_obj.get("intent", "unclear")
    confidence = intent_obj.get("confidence", 0.0)

    # --- Manual override: user prefixes with @code, @data, etc. ---
    override = _detect_override(message)
    if override:
        intent = override
        message = _strip_override(message)  # clean prefix before sending
        print(f"[router] Manual override detected → routing to '{intent}'")

    # --- Confidence threshold check ---
    elif confidence < CONFIDENCE_THRESHOLD and intent != "unclear":
        print(f"[router] Low confidence ({confidence}) → treating as 'unclear'")
        intent = "unclear"

    # --- Select system prompt ---
    system_prompt = SYSTEM_PROMPTS.get(intent, SYSTEM_PROMPTS["unclear"])

    print(f"[router] Routing to expert: '{intent}' (confidence={confidence})")

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=700,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": message},
            ],
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"[router] Error generating response: {e}"


# ── helpers 

_VALID_OVERRIDES = {"code", "data", "writing", "career"}

def _detect_override(message: str) -> str | None:
    """Detects @intent prefix e.g. '@code Fix this bug'"""
    stripped = message.strip()
    if stripped.startswith("@"):
        token = stripped.split()[0][1:].lower()  # remove '@'
        if token in _VALID_OVERRIDES:
            return token
    return None

def _strip_override(message: str) -> str:
    """Removes the @intent prefix from the message."""
    parts = message.strip().split(maxsplit=1)
    return parts[1] if len(parts) > 1 else ""
