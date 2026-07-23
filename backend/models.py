"""
Pydantic models used by the FastAPI backend.

Keeping these in their own module means the API layer (main.py), the
prompt builder, and the AI layer can all import the same shape of data
without duplicating field definitions.
"""

from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class PatientInfo(BaseModel):
    """Structured patient information submitted from the frontend."""

    name: str = Field(..., min_length=1, description="Patient full name")
    age: int = Field(..., ge=0, le=120, description="Patient age in years")
    gender: str = Field(..., description="Patient gender")
    height: Optional[float] = Field(None, gt=0, description="Height in cm")
    weight: Optional[float] = Field(None, gt=0, description="Weight in kg")
    blood_group: Optional[str] = Field(None, description="Blood group, e.g. O+")
    contact_number: Optional[str] = Field(None, description="Optional contact number")

    symptoms: List[str] = Field(..., description="List of reported symptoms")

    duration: str = Field(..., description="How long symptoms have persisted")
    severity: str = Field(..., description="Mild / Moderate / Severe")

    medical_history: Optional[str] = Field("", description="Relevant medical history")
    current_medications: Optional[str] = Field("", description="Medications currently taken")
    allergies: Optional[str] = Field("", description="Known allergies")
    additional_notes: Optional[str] = Field("", description="Any other relevant notes")

    @field_validator("symptoms")
    @classmethod
    def symptoms_not_empty(cls, value: List[str]) -> List[str]:
        cleaned = [s.strip() for s in value if s and s.strip()]
        if not cleaned:
            raise ValueError("At least one symptom must be provided.")
        return cleaned

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Name cannot be blank.")
        return value.strip()


class AnalysisResponse(BaseModel):
    """Response returned by the /analyze endpoint."""

    success: bool
    report_markdown: str
    patient_name: str
    severity: str
    generated_at: str
    error: Optional[str] = None
