"""Start with a single cloud credential entered at a hidden prompt."""
import os
import sys
from getpass import getpass

from app import main
from providers import KEYS

if __name__ == "__main__":
    if not sys.stdin.isatty():
        raise SystemExit("Use an interactive terminal.")
    name = input("Choose OpenAI, Anthropic or Gemini: ").strip()
    if name not in KEYS:
        raise SystemExit("Use the exact provider name shown above.")
    key = getpass("API key (hidden): ").strip()
    if not key:
        raise SystemExit("Empty API key.")
    os.environ[KEYS[name]] = key
    main()
