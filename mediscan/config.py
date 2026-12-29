"""Configuration for MediScan AI.

Secrets are read (in order) from Streamlit secrets, then environment
variables. Nothing secret is hard-coded, and the app still starts in a
limited "demo" mode when no secrets are configured.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# Display name -> gTTS / explanation language code
LANGUAGES: dict[str, str] = {
    "English": "en",
    "हिंदी (Hindi)": "hi",
    "తెలుగు (Telugu)": "te",
    "தமிழ் (Tamil)": "ta",
    "मराठी (Marathi)": "mr",
    "বাংলা (Bengali)": "bn",
    "ગુજરાતી (Gujarati)": "gu",
    "ಕನ್ನಡ (Kannada)": "kn",
    "മലയാളം (Malayalam)": "ml",
    "ਪੰਜਾਬੀ (Punjabi)": "pa",
}

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
MATCH_THRESHOLD = 55.0      # below this we abstain: honest "not sure"
CONFIDENT_THRESHOLD = 85.0  # below this, ask the user to confirm the match


def _setting(name: str) -> str | None:
    """Read a setting from Streamlit secrets or the environment."""
    try:
        import streamlit as st

        value = st.secrets.get(name)  # type: ignore[attr-defined]
        if value:
            return str(value).strip()
    except Exception:
        pass  # no secrets file / not running under Streamlit
    value = os.environ.get(name)
    return value.strip() if value else None


@dataclass(frozen=True)
class Settings:
    supabase_url: str | None
    supabase_key: str | None
    gemini_api_key: str | None
    gemini_model: str

    @property
    def has_database(self) -> bool:
        return bool(self.supabase_url and self.supabase_key)

    @property
    def has_ai(self) -> bool:
        return bool(self.gemini_api_key)

    @property
    def demo_mode(self) -> bool:
        return not (self.has_database and self.has_ai)


def load_settings() -> Settings:
    url = _setting("SUPABASE_URL")
    if url:
        # Accept both the project URL and the REST URL people often paste.
        url = url.rstrip("/").removesuffix("/rest/v1").rstrip("/")
    return Settings(
        supabase_url=url,
        supabase_key=_setting("SUPABASE_KEY"),
        gemini_api_key=_setting("GEMINI_API_KEY"),
        gemini_model=_setting("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL,
    )
