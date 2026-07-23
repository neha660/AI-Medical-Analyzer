"""
Streamlit frontend for the AI Medical Symptom Analysis system.

Run with (from the project root):
    streamlit run frontend/app.py
"""

import re
from datetime import datetime, date

import streamlit as st

from styles import inject_css
from api import analyze_patient, BackendError

# --------------------------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Medical Symptom Analyzer",
    page_icon="🏥",
    layout="wide",
)

COMMON_SYMPTOMS = [
    "Fever", "Headache", "Cough", "Sore Throat", "Fatigue", "Nausea",
    "Vomiting", "Diarrhea", "Chest Pain", "Shortness of Breath",
    "Dizziness", "Body Ache", "Runny Nose", "Loss of Appetite",
    "Abdominal Pain", "Joint Pain", "Rash", "Chills",
]

SECTION_ICONS = {
    "summary": "🩺",
    "possible conditions": "🦠",
    "explanation": "📖",
    "immediate care suggestions": "💊",
    "recommended tests": "🧪",
    "lifestyle advice": "🏃",
    "diet recommendation": "🥗",
    "warning signs": "⚠️",
    "when to see a doctor": "👨‍⚕️",
    "disclaimer": "📄",
}

# --------------------------------------------------------------------------
# SESSION STATE INITIALIZATION
# --------------------------------------------------------------------------
def init_state():
    defaults = {
        "symptoms": [],
        "dark_mode": False,
        "analysis_result": None,
        "recent_analyses": [],
        "editing_index": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_state()
st.markdown(inject_css(st.session_state.dark_mode), unsafe_allow_html=True)

# --------------------------------------------------------------------------
# SIDEBAR
# --------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🏥 Hospital Info")
    st.markdown(
        "**City Care General Hospital**\n\n"
        "📍 24/7 AI Symptom Triage Desk\n\n"
        f"📅 {date.today().strftime('%B %d, %Y')}"
    )

    st.divider()
    st.markdown("### 🌗 Display")
    st.session_state.dark_mode = st.toggle("Dark mode", value=st.session_state.dark_mode)

    st.divider()
    st.markdown("### 🧮 BMI Calculator")
    bmi_h = st.number_input("Height (cm)", min_value=50.0, max_value=250.0, value=170.0, key="bmi_h")
    bmi_w = st.number_input("Weight (kg)", min_value=10.0, max_value=300.0, value=65.0, key="bmi_w")
    if bmi_h:
        bmi = bmi_w / ((bmi_h / 100) ** 2)
        st.metric("BMI", f"{bmi:.1f}")
        if bmi < 18.5:
            st.info("Underweight")
        elif bmi < 25:
            st.success("Normal weight")
        elif bmi < 30:
            st.warning("Overweight")
        else:
            st.error("Obese range")

    st.divider()
    st.markdown("### 💡 Health Tip")
    tips = [
        "Stay hydrated — aim for 8 glasses of water a day.",
        "Adults should get 7-9 hours of sleep per night.",
        "Wash your hands regularly to avoid infections.",
        "Regular light exercise boosts immunity.",
        "Don't skip breakfast — it fuels your morning.",
    ]
    st.info(tips[date.today().day % len(tips)])

    if st.session_state.recent_analyses:
        st.divider()
        st.markdown("### 🕘 Recent Analyses")
        for item in reversed(st.session_state.recent_analyses[-5:]):
            st.caption(f"{item['name']} — {item['time']}")

# --------------------------------------------------------------------------
# HERO SECTION
# --------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-banner">
        <h1>🏥 AI Medical Symptom Analyzer</h1>
        <p>Describe your symptoms and receive an AI-powered preliminary health assessment.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# PATIENT INFORMATION
# --------------------------------------------------------------------------
st.markdown('<div class="section-title">👤 Patient Information</div>', unsafe_allow_html=True)
with st.container():
    c1, c2, c3 = st.columns(3)
    with c1:
        name = st.text_input("Full Name*")
        age = st.number_input("Age*", min_value=0, max_value=120, value=25)
    with c2:
        gender = st.selectbox("Gender*", ["Male", "Female", "Other"])
        height = st.number_input("Height (cm)", min_value=0.0, max_value=250.0, value=170.0)
    with c3:
        weight = st.number_input("Weight (kg)", min_value=0.0, max_value=300.0, value=65.0)
        blood_group = st.selectbox(
            "Blood Group", ["Unknown", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        )
    contact_number = st.text_input("Contact Number (optional)")

st.divider()

# --------------------------------------------------------------------------
# SYMPTOM MANAGER
# --------------------------------------------------------------------------
st.markdown('<div class="section-title">🦠 Symptom Manager</div>', unsafe_allow_html=True)

st.caption("Quick add common symptoms:")
quick_cols = st.columns(6)
for i, sym in enumerate(COMMON_SYMPTOMS):
    with quick_cols[i % 6]:
        if st.button(sym, key=f"quick_{sym}"):
            if sym not in st.session_state.symptoms:
                st.session_state.symptoms.append(sym)
                st.toast(f"Added: {sym}")

search_col, add_col = st.columns([3, 1])
with search_col:
    custom_symptom = st.text_input("Search or add a custom symptom", key="custom_symptom_input")
with add_col:
    st.write("")
    st.write("")
    if st.button("➕ Add Symptom"):
        if custom_symptom.strip():
            st.session_state.symptoms.append(custom_symptom.strip())
            st.toast(f"Added: {custom_symptom.strip()}")
        else:
            st.warning("Type a symptom first.")

# Display symptoms as editable/removable cards
if st.session_state.symptoms:
    st.write("**Current symptoms:**")
    for idx, sym in enumerate(st.session_state.symptoms):
        row = st.columns([6, 1, 1, 1])
        if st.session_state.editing_index == idx:
            new_val = row[0].text_input("Edit", value=sym, key=f"edit_input_{idx}", label_visibility="collapsed")
            if row[1].button("💾", key=f"save_{idx}"):
                st.session_state.symptoms[idx] = new_val.strip() or sym
                st.session_state.editing_index = None
                st.rerun()
        else:
            row[0].markdown(f'<span class="symptom-chip">✓ {sym}</span>', unsafe_allow_html=True)
            if row[1].button("✏️", key=f"editbtn_{idx}"):
                st.session_state.editing_index = idx
                st.rerun()
        if row[2].button("⬆️", key=f"up_{idx}", disabled=(idx == 0)):
            st.session_state.symptoms[idx - 1], st.session_state.symptoms[idx] = (
                st.session_state.symptoms[idx], st.session_state.symptoms[idx - 1]
            )
            st.rerun()
        if row[3].button("🗑️", key=f"del_{idx}"):
            st.session_state.symptoms.pop(idx)
            st.rerun()

    if st.button("🧹 Clear All Symptoms"):
        st.session_state.symptoms = []
        st.rerun()
else:
    st.caption("No symptoms added yet.")

st.divider()

# --------------------------------------------------------------------------
# ADDITIONAL INFORMATION
# --------------------------------------------------------------------------
st.markdown('<div class="section-title">📋 Additional Information</div>', unsafe_allow_html=True)
d1, d2 = st.columns(2)
with d1:
    duration = st.selectbox("Duration", ["1 day", "2-3 days", "1 week", "More than 1 week"])
with d2:
    severity = st.selectbox("Severity", ["Mild", "Moderate", "Severe"])

medical_history = st.text_area("Medical History", placeholder="e.g. Asthma, Diabetes...")
current_medications = st.text_area("Current Medications", placeholder="e.g. Paracetamol")
allergies = st.text_area("Allergies", placeholder="e.g. Penicillin")
additional_notes = st.text_area("Additional Notes", placeholder="Anything else relevant...")

st.divider()

# --------------------------------------------------------------------------
# ANALYSIS TRIGGER
# --------------------------------------------------------------------------
def parse_report_sections(markdown_text: str) -> dict:
    """Split the Gemini markdown response into named sections for display."""
    pattern = r"(?:^|\n)#{0,3}\s*\d*\.?\s*(" + "|".join(
        re.escape(k) for k in [
            "Summary", "Possible Conditions", "Explanation",
            "Immediate Care Suggestions", "Recommended Tests",
            "Lifestyle Advice", "Diet Recommendation",
            "Warning Signs \\(Red Flags\\)", "Warning Signs",
            "When to See a Doctor", "Disclaimer",
        ]
    ) + r")\s*:?\s*\n"
    matches = list(re.finditer(pattern, markdown_text, flags=re.IGNORECASE))
    sections = {}
    for i, m in enumerate(matches):
        title = m.group(1).strip().rstrip(":")
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(markdown_text)
        sections[title] = markdown_text[start:end].strip()
    if not sections:
        sections["Full Report"] = markdown_text
    return sections


def severity_badge(sev: str) -> str:
    sev_lower = sev.lower()
    if sev_lower == "mild":
        return '<span class="badge-low">🟢 Mild</span>'
    if sev_lower == "moderate":
        return '<span class="badge-moderate">🟡 Moderate</span>'
    return '<span class="badge-high">🔴 Severe</span>'


st.markdown('<div class="section-title">🤖 AI Analysis</div>', unsafe_allow_html=True)

if st.button("🔍 Generate Medical Analysis", use_container_width=True):
    if not name.strip():
        st.error("Please enter the patient's name.")
    elif not st.session_state.symptoms:
        st.error("Please add at least one symptom before analyzing.")
    else:
        payload = {
            "name": name,
            "age": age,
            "gender": gender,
            "height": height,
            "weight": weight,
            "blood_group": blood_group,
            "contact_number": contact_number,
            "symptoms": st.session_state.symptoms,
            "duration": duration,
            "severity": severity,
            "medical_history": medical_history,
            "current_medications": current_medications,
            "allergies": allergies,
            "additional_notes": additional_notes,
        }

        progress = st.progress(0, text="Analyzing symptoms...")
        try:
            with st.spinner("Consulting AI..."):
                progress.progress(40, text="Consulting AI...")
                result = analyze_patient(payload)
                progress.progress(85, text="Preparing report...")

            st.session_state.analysis_result = result
            st.session_state.recent_analyses.append(
                {"name": name, "time": datetime.now().strftime("%H:%M:%S")}
            )
            progress.progress(100, text="Done!")
            st.success("Analysis complete!")

        except BackendError as e:
            st.error(f"❌ {e}")
        finally:
            progress.empty()

st.divider()

# --------------------------------------------------------------------------
# RESULT PAGE
# --------------------------------------------------------------------------
result = st.session_state.analysis_result
if result:
    st.markdown('<div class="section-title">📑 Medical Assessment Report</div>', unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3)
    m1.metric("Patient", result["patient_name"])
    m2.markdown(f"**Severity:** {severity_badge(result['severity'])}", unsafe_allow_html=True)
    m3.metric("Generated At", result["generated_at"].split("T")[1][:8])

    sections = parse_report_sections(result["report_markdown"])

    tabs = st.tabs(list(sections.keys()))
    for tab, (title, content) in zip(tabs, sections.items()):
        with tab:
            icon = SECTION_ICONS.get(title.lower().split(" (")[0], "📌")
            st.markdown(f"#### {icon} {title}")
            st.markdown(content if content else "_No content returned for this section._")

    st.divider()
    st.markdown('<div class="section-title">⬇️ Download Report</div>', unsafe_allow_html=True)

    report_text = (
        f"AI MEDICAL SYMPTOM ANALYSIS REPORT\n"
        f"Generated: {result['generated_at']}\n"
        f"Patient: {result['patient_name']}\n"
        f"Severity: {result['severity']}\n"
        f"Symptoms: {', '.join(st.session_state.symptoms)}\n\n"
        f"{result['report_markdown']}\n"
    )

    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            "📄 Download as Text",
            data=report_text,
            file_name=f"medical_report_{result['patient_name'].replace(' ', '_')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with dl2:
        try:
            from fpdf import FPDF

            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Helvetica", size=11)
            for line in report_text.split("\n"):
                pdf.multi_cell(0, 6, line)
            pdf_bytes = bytes(pdf.output(dest="S"))
            st.download_button(
                "🧾 Download as PDF",
                data=pdf_bytes,
                file_name=f"medical_report_{result['patient_name'].replace(' ', '_')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except ImportError:
            st.caption("Install `fpdf2` (see requirements.txt) to enable PDF export.")

    if st.button("🔄 Reset Form / Start New Analysis"):
        st.session_state.symptoms = []
        st.session_state.analysis_result = None
        st.rerun()
