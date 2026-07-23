# AI Medical Symptom Analyzer

A full-stack AI-powered symptom analysis app with a FastAPI backend, a
Streamlit "Hospital Management System" style frontend, and Google Gemini
for the medical assessment generation.

⚠️ **This tool provides preliminary, non-diagnostic information only and is
not a substitute for professional medical advice.**

## Project Structure

```
Medical-AI-System/
├── frontend/
│   ├── app.py        # Streamlit UI
│   ├── styles.py      # Theme / CSS (light + dark mode)
│   └── api.py         # HTTP client to the FastAPI backend
├── backend/
│   ├── main.py         # FastAPI app + /analyze endpoint
│   ├── ai.py            # Gemini client wrapper
│   ├── models.py         # Pydantic request/response models
│   └── prompt_builder.py # Builds the medical prompt sent to Gemini
├── assets/
│   └── hospital_logo.png  # Add your own logo here (optional)
├── requirements.txt
├── .env.example
└── README.md
```

## Important note: adapted from Colab to VS Code

The original spec used `google.colab.userdata` to read the API key, which
only works inside a Google Colab notebook. Since this runs locally in
VS Code, `backend/ai.py` instead loads the key from a `.env` file with
`python-dotenv`. The actual Gemini call pattern
(`genai.configure` → `GenerativeModel` → `start_chat`) is unchanged.

Also note: `gemini-3.1-flash-lite` was used as requested for the model name.
If your API key doesn't have access to that exact model string, you can
change it in `.env` (`GEMINI_MODEL_NAME`) without touching any code.

## Setup

1. **Create a virtual environment** (from the `Medical-AI-System` folder):
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # macOS/Linux
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your API key:**
   - Copy `.env.example` to `.env`
   - Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Paste it into `.env` as `GOOGLE_API_KEY=...`

## Running the app

You need **two terminals**, both opened at the `Medical-AI-System` root folder.

**Terminal 1 — start the backend:**
```bash
uvicorn backend.main:app --reload --port 8000
```

**Terminal 2 — start the frontend:**
```bash
streamlit run frontend/app.py
```

Then open the URL Streamlit prints (usually `http://localhost:8501`).

## Features

- Patient information form (name, age, gender, height, weight, blood group, contact)
- Interactive symptom manager: quick-add common symptoms, custom search/add,
  inline edit, reorder, delete, clear all
- Duration / severity dropdowns, medical history, medications, allergies, notes
- Animated "Generate Medical Analysis" button with progress states
- Tabbed result view with icons for each section (Summary, Possible Conditions,
  Explanation, Care Suggestions, Tests, Lifestyle, Diet, Warning Signs,
  Doctor Recommendation, Disclaimer)
- Color severity badges (green / yellow / red)
- Downloadable report as **.txt** and **.pdf**
- Sidebar: hospital info card, dark/light mode toggle, BMI calculator,
  rotating health tip, recent analyses history
- Friendly error handling for a missing API key, backend not running,
  empty symptoms, or Gemini failures

## Troubleshooting

| Problem | Fix |
|---|---|
| "Could not reach the backend" | Make sure `uvicorn` is running in a separate terminal on port 8000 |
| "GOOGLE_API_KEY is not set" | Check your `.env` file exists and has a valid key |
| Gemini model errors | Try a different value for `GEMINI_MODEL_NAME` in `.env` |
| PDF download missing | Run `pip install fpdf2` |
