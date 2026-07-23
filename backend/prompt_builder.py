"""
Builds the detailed medical-assessment prompt sent to Gemini.

Isolating this logic means the wording of the prompt can be tuned
without touching the API layer or the Gemini client code.
"""

from backend.models import PatientInfo


def build_medical_prompt(patient: PatientInfo) -> str:
    """Construct the full prompt string for a given patient."""

    symptoms_list = "\n".join(f"- {s}" for s in patient.symptoms)

    height_str = f"{patient.height} cm" if patient.height else "Not provided"
    weight_str = f"{patient.weight} kg" if patient.weight else "Not provided"

    prompt = f"""You are an experienced medical AI assistant.

Based on the patient information below, generate a professional medical assessment.

Patient Details:
Name: {patient.name}
Age: {patient.age}
Gender: {patient.gender}
Height: {height_str}
Weight: {weight_str}

Symptoms:
{symptoms_list}

Duration: {patient.duration}

Severity: {patient.severity}

Medical History: {patient.medical_history or "None reported"}

Current Medications: {patient.current_medications or "None reported"}

Allergies: {patient.allergies or "None reported"}

Additional Notes: {patient.additional_notes or "None"}

Return your answer in the following format, using markdown headings and bullet points:

1. Summary

2. Possible Conditions
(List likelihood from High to Low)

3. Explanation

4. Immediate Care Suggestions

5. Recommended Tests

6. Lifestyle Advice

7. Diet Recommendation

8. Warning Signs (Red Flags)

9. When to See a Doctor

10. Disclaimer

Do not diagnose with certainty. Always mention that this is not a replacement for a physician.
"""
    return prompt
