import json
import os
from datetime import datetime, timezone

LOG_FILE = os.getenv("LOG_FILE", "route_log.jsonl")


def log_route(
    user_message: str,
    intent: str,
    confidence: float,
    final_response: str,
) -> None:
    """
    Appends a single JSON log entry to route_log.jsonl.
    Each line is one complete JSON object (JSON Lines format).
    """
    entry = {
        "timestamp":      datetime.now(timezone.utc).isoformat(),
        "user_message":   user_message,
        "intent":         intent,
        "confidence":     confidence,
        "final_response": final_response,
    }

    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as e:
        print(f"[logger] Failed to write log: {e}")
