"""
CSS theme for the Hospital Management style UI.

Two palettes (light / dark) are provided; app.py switches between them
based on st.session_state["dark_mode"].
"""

LIGHT_THEME = {
    "bg": "#FFFFFF",
    "primary": "#1565C0",       # medical blue
    "accent": "#81C784",        # light green
    "card_bg": "#F7FAFC",
    "text": "#1A1A1A",
    "muted": "#5A6B7B",
}

DARK_THEME = {
    "bg": "#0F1720",
    "primary": "#4FA3F7",
    "accent": "#81C784",
    "card_bg": "#1B2530",
    "text": "#EAEFF4",
    "muted": "#9AA9B8",
}


def get_theme(dark_mode: bool) -> dict:
    return DARK_THEME if dark_mode else LIGHT_THEME


def inject_css(dark_mode: bool = False) -> str:
    t = get_theme(dark_mode)
    return f"""
    <style>
    .stApp {{
        background-color: {t['bg']};
        color: {t['text']};
    }}

    /* Hero section */
    .hero-banner {{
        background: linear-gradient(135deg, {t['primary']} 0%, {t['accent']} 100%);
        padding: 2.2rem 2rem;
        border-radius: 18px;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 24px rgba(0,0,0,0.15);
    }}
    .hero-banner h1 {{
        margin: 0;
        font-size: 2.1rem;
        font-weight: 700;
    }}
    .hero-banner p {{
        margin-top: 0.4rem;
        font-size: 1.05rem;
        opacity: 0.95;
    }}

    /* Generic card */
    .card {{
        background-color: {t['card_bg']};
        border-radius: 16px;
        padding: 1.2rem 1.4rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 14px rgba(0,0,0,0.08);
        border: 1px solid rgba(0,0,0,0.05);
    }}

    /* Symptom chip */
    .symptom-chip {{
        display: inline-block;
        background-color: {t['primary']};
        color: white;
        padding: 0.35rem 0.9rem;
        border-radius: 999px;
        margin: 0.2rem;
        font-size: 0.9rem;
    }}

    /* Severity badges */
    .badge-low {{
        background-color: #43A047; color: white; padding: 0.25rem 0.75rem;
        border-radius: 999px; font-weight: 600; font-size: 0.85rem;
    }}
    .badge-moderate {{
        background-color: #FBC02D; color: #333; padding: 0.25rem 0.75rem;
        border-radius: 999px; font-weight: 600; font-size: 0.85rem;
    }}
    .badge-high {{
        background-color: #E53935; color: white; padding: 0.25rem 0.75rem;
        border-radius: 999px; font-weight: 600; font-size: 0.85rem;
    }}

    .section-title {{
        font-weight: 700;
        font-size: 1.1rem;
        color: {t['primary']};
        margin-bottom: 0.3rem;
    }}

    div.stButton > button {{
        background-color: {t['primary']};
        color: white;
        border-radius: 12px;
        padding: 0.6rem 1.4rem;
        font-weight: 600;
        border: none;
    }}
    div.stButton > button:hover {{
        opacity: 0.9;
    }}
    </style>
    """
