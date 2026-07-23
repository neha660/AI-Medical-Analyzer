"""
Gemini client wrapper.

NOTE ON ADAPTATION FROM COLAB:
The original spec used `google.colab.userdata` to fetch the API key, which
only works inside a Google Colab notebook. Since this project runs locally
in VS Code, the key is instead loaded from a `.env` file via python-dotenv.
Everything else (genai.configure / GenerativeModel / start_chat) is the
same google-generativeai library call pattern as Colab.
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# Model name is read from .env so it can be swapped without touching code
# if the exact model string changes or isn't available on your API key.
MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-3.1-flash-lite")

_model = None
_chat = None


class GeminiNotConfiguredError(Exception):
    """Raised when the Gemini API key is missing."""


def _get_chat():
    """Lazily initialize the Gemini model and chat session."""
    global _model, _chat

    if not GOOGLE_API_KEY:
        raise GeminiNotConfiguredError(
            "GOOGLE_API_KEY is not set. Add it to your .env file."
        )

    if _model is None:
        genai.configure(api_key=GOOGLE_API_KEY)
        _model = genai.GenerativeModel(MODEL_NAME)
        _chat = _model.start_chat(history=[])

    return _chat


def generate_medical_analysis(prompt: str) -> str:
    """Send the prompt to Gemini and return the response text."""
    chat = _get_chat()
    response = chat.send_message(prompt)
    return response.text
