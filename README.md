# 💊 MediScan AI

AI-powered medicine scanner with multi-language voice output.

## Features
- Live camera scan & photo upload
- OCR with EasyOCR + fuzzy matching (250k+ medicine database on Supabase)
- AI explanation with Google Gemini
- Voice output in 10 Indian languages (gTTS)

## Run Locally
1. `python -m venv venv`
2. `.\venv\Scripts\Activate.ps1`
3. `pip install -r requirements.txt`
4. Create `.streamlit/secrets.toml` with `SUPABASE_URL`, `SUPABASE_KEY`, `GEMINI_API_KEY`
5. `streamlit run app.py`

## Disclaimer
For informational purposes only. Always consult a doctor.