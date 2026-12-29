"""MediScan AI v3 — entry point. Run: streamlit run app.py

  config.py    settings & languages     matching.py  accuracy engine
  services.py  Supabase/OCR/Gemini/gTTS  ui.py        Gen Z theme & cards
"""

from __future__ import annotations

import streamlit as st

from mediscan import ui
from mediscan.config import LANGUAGES, load_settings
from mediscan.matching import Medicine, parse_expiry
from mediscan.services import (
    ServiceError, alternatives_for, explain_medicine, extract_text,
    find_medicines, load_sample_rows, synthesise_speech, typed_suggestions,
)

st.set_page_config(
    page_title="MediScan AI v3 — Dawai ka scene clear 💊",
    page_icon="💊",
    layout="centered",
    initial_sidebar_state="collapsed",
)
ui.apply_theme()
settings = load_settings()

st.session_state.setdefault("assessment", None)
st.session_state.setdefault("raw_text", "")
st.session_state.setdefault("ocr_lines", [])
st.session_state.setdefault("quality_tips", [])
st.session_state.setdefault("history", [])
st.session_state.setdefault("favorites", [])


def run_search(query_text: str) -> None:
    st.session_state.raw_text = query_text
    try:
        with st.spinner("Database mein dhoondh rahe hain… 🔍"):
            st.session_state.assessment = find_medicines(settings, query_text)
    except ServiceError as error:
        st.session_state.assessment = None
        st.error(str(error))


def scan_photo(image_bytes: bytes) -> None:
    try:
        with st.spinner("Photo padh rahe hain… (pehli baar OCR model load hoga)"):
            result = extract_text(image_bytes)
    except ServiceError as error:
        st.error(str(error))
        return
    st.session_state.ocr_lines = result.lines
    st.session_state.quality_tips = result.quality_tips
    if result.text:
        run_search(result.text)
    else:
        st.error(
            "Photo se text nahi padha gaya. Better light, steady haath, "
            "aur naam frame mein bada rakho — ya naam type kar do."
        )


def show_result(medicine: Medicine, language_name: str, lang_code: str,
                voice: bool, confident: bool, close_call: bool) -> None:
    cache_key = (medicine.name, language_name)
    cache = st.session_state.setdefault("explanations", {})
    if cache_key not in cache:
        try:
            with st.spinner(f"{language_name} mein samjha rahe hain…"):
                cache[cache_key] = explain_medicine(
                    settings, medicine, language_name)
        except ServiceError as error:
            cache[cache_key] = (
                f"**What it is:** {medicine.name} contains "
                f"{medicine.composition}. Please ask a doctor or "
                "pharmacist for personal advice."
            )
            st.warning(str(error))
    explanation = cache[cache_key]

    expiry = parse_expiry(st.session_state.raw_text)
    ui.expiry_banner(expiry.label, expiry.expired, expiry.expires_soon,
                     expiry.batch)
    ui.medicine_card(medicine, explanation, confident=confident,
                     close_call=close_call)

    if medicine.name not in st.session_state.history:
        st.session_state.history.insert(0, medicine.name)

    col_fav, col_voice, col_dl = st.columns(3)
    with col_fav:
        is_fav = medicine.name in st.session_state.favorites
        if st.button("⭐ Favourite hai" if is_fav else "☆ Favourite karo",
                     key="fav"):
            if is_fav:
                st.session_state.favorites.remove(medicine.name)
            else:
                st.session_state.favorites.insert(0, medicine.name)
            st.rerun()
    with col_voice:
        listen = voice and st.button("🔊 Suno", key="listen")
    with col_dl:
        st.download_button(
            "⬇️ Explanation",
            data=f"{medicine.name}\nContains: {medicine.composition}\n\n"
                 f"{explanation}\n\nFor general information only — "
                 "not medical advice.",
            file_name="mediscan-explanation.txt", mime="text/plain",
        )
    if listen:
        audio_cache = st.session_state.setdefault("audio", {})
        if cache_key not in audio_cache:
            spoken = (f"This is {medicine.name}. {explanation}"
                      if lang_code == "en"
                      else f"{medicine.name}. {explanation}")
            try:
                with st.spinner("Voice bana rahe hain…"):
                    audio_cache[cache_key] = synthesise_speech(
                        spoken, lang_code)
            except ServiceError as error:
                st.info(str(error))
        if cache_key in audio_cache:
            st.audio(audio_cache[cache_key], format="audio/mp3",
                     autoplay=True)

    assessment = st.session_state.assessment
    candidates = assessment.candidates if assessment else []
    ui.alternatives_section(
        alternatives_for(settings, medicine, candidates))


# -------------------------------------------------------------------- page
ui.hero()
if settings.demo_mode:
    ui.demo_notice(len(load_sample_rows()))

col_lang, col_voice = st.columns([3, 2])
with col_lang:
    language_name = st.selectbox(
        "Explanation language / अपनी भाषा चुनें", list(LANGUAGES))
lang_code = LANGUAGES[language_name]
with col_voice:
    st.write("")
    voice_on = st.toggle("🔊 Read aloud", value=True)

st.markdown("### 📸 Photo tips — sahi scan, sahi jawab")
st.caption(
    "Naam bada aur seedha rakho · achhi light, flash glare nahi · "
    "strip flat rakho · expiry date bhi frame mein lo toh hum check kar denge."
)

tab_camera, tab_upload, tab_type = st.tabs(
    ["📷 Live camera", "🖼️ Upload photo", "⌨️ Naam type karo"])

with tab_camera:
    camera_image = st.camera_input("Medicine ke naam ki clear photo lo")
    if camera_image and st.button("Scan karo 🚀", type="primary",
                                   key="scan_camera"):
        scan_photo(camera_image.getvalue())

with tab_upload:
    uploaded = st.file_uploader(
        "Medicine photo choose karo", type=["png", "jpg", "jpeg", "webp"])
    if uploaded:
        st.image(uploaded, caption="Tumhari photo", use_container_width=True)
        if st.button("Scan karo 🚀", type="primary", key="scan_upload"):
            scan_photo(uploaded.getvalue())

with tab_type:
    typed = st.text_input(
        "Medicine ka naam",
        placeholder="e.g. Dolo 650, Augmentin 625, Cetirizine 10",
        help="Camera nahi hai? Koi baat nahi — naam type karo, kaam ho jayega.",
        key="typed_name",
    )
    if typed.strip():
        suggestions = typed_suggestions(typed.strip())
        if suggestions:
            st.caption("Suggestions: " + " · ".join(suggestions[:6]))
    if st.button("Search karo 🔍", type="primary",
                 key="search_typed") and typed.strip():
        st.session_state.ocr_lines = []
        st.session_state.quality_tips = []
        run_search(typed.strip())

# ------------------------------------------------------------------ result
assessment = st.session_state.assessment
for tip in st.session_state.quality_tips:
    st.info(f"📸 {tip}")

if st.session_state.raw_text and assessment is not None and assessment.abstained:
    st.warning(f"🤔 {assessment.message}")
    with st.expander("Humne kya padha / search kiya"):
        st.write(st.session_state.raw_text)
        for line, conf in st.session_state.ocr_lines:
            st.write(f"• {line}  ({conf:.0%} confidence)")

if assessment is not None and assessment.candidates:
    candidates = assessment.candidates
    if assessment.close_call:
        st.warning(f"👀 {assessment.message}")
    if len(candidates) > 1:
        labels = [f"{m.name}  ·  {m.score:.0f}% match" for m in candidates]
        choice = st.radio("Closest matches — apni wali confirm karo 👇",
                          labels, index=0)
        selected = candidates[labels.index(choice)]
    else:
        selected = candidates[0]
    show_result(selected, language_name, lang_code, voice_on,
                confident=assessment.confident and selected is candidates[0],
                close_call=assessment.close_call)
    with st.expander("Humne kya padha / search kiya"):
        st.write(st.session_state.raw_text)
        for line, conf in st.session_state.ocr_lines:
            st.write(f"• {line}  ({conf:.0%} confidence)")

col_hist, col_favs = st.columns(2)
with col_hist:
    if st.session_state.history:
        with st.expander("🕘 Recent scans"):
            for name in st.session_state.history[:8]:
                st.write(f"• {name}")
with col_favs:
    if st.session_state.favorites:
        with st.expander("⭐ Favourites"):
            for name in st.session_state.favorites[:8]:
                st.write(f"• {name}")

st.divider()
ui.disclaimer()
