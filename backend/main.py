"""
FastAPI backend for the AI Medical Symptom Analysis system.

Run with:
    uvicorn backend.main:app --reload --port 8000
(run from the Medical-AI-System project root so the `backend` package resolves)
"""

from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.models import PatientInfo, AnalysisResponse
from backend.prompt_builder import build_medical_prompt
from backend.ai import generate_medical_analysis, GeminiNotConfiguredError

app = FastAPI(
    title="AI Medical Symptom Analysis API",
    description="Backend for the AI-powered Hospital Management style symptom analyzer.",
    version="1.0.0",
)

# Allow the Streamlit frontend (running on a different port) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    """Simple health check."""
    return {"status": "ok", "service": "AI Medical Symptom Analysis API"}


@app.post("/analyze", response_model=AnalysisResponse)
def analyze(patient: PatientInfo):
    """
    Accept structured patient information, build a medical prompt,
    send it to Gemini, and return a structured analysis.
    """
    try:
        prompt = build_medical_prompt(patient)
        report_text = generate_medical_analysis(prompt)

        return AnalysisResponse(
            success=True,
            report_markdown=report_text,
            patient_name=patient.name,
            severity=patient.severity,
            generated_at=datetime.now().isoformat(),
        )

    except GeminiNotConfiguredError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    except Exception as exc:
        # Catch-all for Gemini timeouts / unexpected API errors so the
        # frontend always gets a clean JSON error instead of a raw 500 trace.
        raise HTTPException(
            status_code=502,
            detail=f"AI analysis failed: {exc}",
        )
