"""
llm-intent-router — main entry point
======================================
Run modes:
  1. Interactive CLI  : python -m app.main
  2. Run test suite   : python -m app.main --test
"""

import sys
import os
from dotenv import load_dotenv

load_dotenv()  # load .env before importing app modules

from app.classifier import classify_intent
from app.router     import route_and_respond
from app.logger     import log_route

# ── 15 required test messages
TEST_MESSAGES = [
    "how do i sort a list of objects in python?",
    "explain this sql query for me",
    "This paragraph sounds awkward, can you help me fix it?",
    "I'm preparing for a job interview, any tips?",
    "what's the average of these numbers: 12, 45, 23, 67, 34",
    "Help me make this better.",
    "I need to write a function that takes a user id and returns their profile, but also i need help with my resume.",
    "hey",
    "Can you write me a poem about clouds?",
    "Rewrite this sentence to be more professional.",
    "I'm not sure what to do with my career.",
    "what is a pivot table",
    "fxi thsi bug pls: for i in range(10) print(i)",
    "How do I structure a cover letter?",
    "My boss says my writing is too verbose.",
]


def process_message(message: str) -> None:
    """Full pipeline: classify → route → log → print."""
    print("\n" + "═" * 60)
    print(f"📨  User : {message}")

    # Step 1 — classify
    intent_obj = classify_intent(message)
    intent     = intent_obj["intent"]
    confidence = intent_obj["confidence"]
    print(f"🔍  Intent: {intent}  |  Confidence: {confidence}")

    # Step 2 — route & respond
    response = route_and_respond(message, intent_obj)
    print(f"🤖  Response:\n{response}")

    # Step 3 — log
    log_route(
        user_message   = message,
        intent         = intent,
        confidence     = confidence,
        final_response = response,
    )
    print("📝  Logged to route_log.jsonl")


def run_tests() -> None:
    print("🚀  Running all 15 test messages...\n")
    for i, msg in enumerate(TEST_MESSAGES, 1):
        print(f"\n[Test {i:02d}/{len(TEST_MESSAGES)}]")
        process_message(msg)
    print("\n\n✅  All tests complete. Check route_log.jsonl for results.")


def run_interactive() -> None:
    print("╔══════════════════════════════════════╗")
    print("║       LLM Intent Router  🚦         ║")
    print("║  Type a message, or 'quit' to exit   ║")
    print("║  Tip: prefix with @code / @data etc  ║")
    print("╚══════════════════════════════════════╝\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in {"quit", "exit", "q"}:
            print("Goodbye!")
            break

        process_message(user_input)


if __name__ == "__main__":
    # Check API key
    if not os.getenv("GROQ_API_KEY"):
        print("❌  Error: GROQ_API_KEY not set. Copy .env.example → .env and add your key.")
        sys.exit(1)

    if "--test" in sys.argv:
        run_tests()
    else:
        run_interactive()
