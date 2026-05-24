#!/usr/bin/env python3
"""List Gemini models available for this API key that support generateContent."""
import sys
from pathlib import Path

_BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_BACKEND))

from dotenv import load_dotenv

load_dotenv(_BACKEND / ".env")


def main() -> None:
    import os

    import google.generativeai as genai

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("GEMINI_API_KEY is not set in backend/.env")
        sys.exit(1)

    genai.configure(api_key=api_key)
    print("Models supporting generateContent:\n")
    for model in genai.list_models():
        methods = getattr(model, "supported_generation_methods", None) or []
        if "generateContent" not in methods:
            continue
        name = getattr(model, "name", "")
        display = getattr(model, "display_name", "")
        print(f"  {name}")
        if display:
            print(f"    display: {display}")


if __name__ == "__main__":
    main()
