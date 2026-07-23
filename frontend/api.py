"""
Thin HTTP client the Streamlit frontend uses to talk to the FastAPI backend.
Keeping this separate from app.py means the UI code never deals with
requests/response handling directly.
"""

import os
import requests

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")


class BackendError(Exception):
    """Raised when the backend returns an error or is unreachable."""


def analyze_patient(payload: dict, timeout: int = 60) -> dict:
    """
    POST patient data to /analyze and return the parsed JSON response.
    Raises BackendError with a friendly message on any failure.
    """
    try:
        response = requests.post(f"{BACKEND_URL}/analyze", json=payload, timeout=timeout)
    except requests.exceptions.ConnectionError:
        raise BackendError(
            "Could not reach the backend. Make sure the FastAPI server is running "
            "(uvicorn backend.main:app --reload --port 8000)."
        )
    except requests.exceptions.Timeout:
        raise BackendError("The AI analysis timed out. Please try again.")

    if response.status_code == 200:
        return response.json()

    # Try to surface the backend's detail message, else fall back generically.
    try:
        detail = response.json().get("detail", "Unknown error")
    except ValueError:
        detail = response.text or "Unknown error"

    raise BackendError(f"Backend error ({response.status_code}): {detail}")
