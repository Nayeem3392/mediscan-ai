# 💊 MediScan AI v3 — Dawai ka scene clear

Scan a medicine photo — or type its name — and get the **right**
medicine, its salt, expiry check and a simple explanation in your
language, read aloud if you wish. Built for elderly and low-literacy
users across 10 Indian languages: English, Hindi, Telugu, Tamil,
Marathi, Bengali, Gujarati, Kannada, Malayalam and Punjabi.

> ⚠️ General information only. MediScan AI does not replace a doctor,
> a prescription, or the label on your medicine. Never take a medicine
> based only on a scan result.

## What's new in v3 (accuracy first)

v2 could give wrong answers: it scored only the medicine name with a
single similarity number, so a wrong strength (Dolo 650 vs 500 mg
paracetamol), OCR confusions (0/O, 5/S, rn/m) or shared generic words
could rank the wrong strip first — and anything above 60% was shown as
a match. v3 fixes the engine, not just the paint:

- **OCR-confusion normalisation** — `d0lo 65O` reads as `dolo 650`
- **Strength intelligence** — exact strength bonus, wrong-strength
  penalty with a visible warning reason
- **Blended scoring** — token + trigram + RapidFuzz, plus composition
  (salt) and manufacturer evidence, dosage-form handling, synonyms
  (acetaminophen = paracetamol)
- **Honest confidence** — calibrated scores, "not sure" abstention
  below threshold, close-call detection that forces you to confirm
- **Better OCR** — upscale/contrast/sharpen preprocessing,
  confidence-ranked lines, photo-quality tips
- **Expiry + batch detection** with expired / expires-soon warnings
- **Same-salt alternatives**, favourites, scan history, typed-search
  suggestions
- **300-medicine demo sample** (was 39) so demo mode actually finds
  common medicines
- **Gen Z UI** — mint/cream, stickers, marquee, bento cards,
  neo-brutalist buttons, Hinglish microcopy

## Run it on your laptop (Windows + VS Code)

1. Install **Python 3.11/3.12** (tick "Add Python to PATH"), **Git** and
   **VS Code**.
2. In PowerShell:

```powershell
cd $HOME\Documents
git clone https://github.com/Nayeem3392/-mediscan-ai.git
cd -mediscan-ai
code .
```

   Already cloned? Just `git pull` inside the folder.

3. In VS Code press **Ctrl + `** for the terminal, then:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

   First install takes a few minutes (EasyOCR/PyTorch is heavy).
   For a light install without photo OCR, use
   `pip install -r requirements-light.txt` — typed search, explanations
   and voice still work.

4. Browser opens at `http://localhost:8501`. No keys? It runs in demo
   mode with the 300-medicine sample. Press **Ctrl + C** to stop.

### Full mode (your database + AI explanations)

Copy `.streamlit/secrets.example.toml` to `.streamlit/secrets.toml`
and fill in your own `SUPABASE_URL`, `SUPABASE_KEY` and
`GEMINI_API_KEY`. Never commit real keys — `secrets.toml` is
git-ignored. The Supabase table is `medicines` with columns
`name, manufacturer, pack_size, composition1, composition2`.

## How matching works

```
photo -> preprocess -> EasyOCR lines (confidence-ranked)
      -> normalise OCR confusions -> candidate search
         (Supabase multi-token + composition, or demo sample)
      -> v3 scoring: name blend + salt/maker evidence
         + strength bonus/penalty + form check
      -> confident / close-call-confirm / honest abstention
      -> grounded structured explanation + voice (10 languages)
```

## Project layout

```
app.py                  Streamlit entry point
mediscan/
  config.py             settings, languages, thresholds
  matching.py           accuracy engine (pure, unit-tested)
  services.py           Supabase / EasyOCR / Gemini / gTTS
  ui.py                 Gen Z theme and cards
data/sample_medicines.csv   300 common medicines for demo mode
tests/test_matching.py      17 accuracy tests
.streamlit/             theme config + secrets example
.vscode/                interpreter, pytest and launch setup
```

## Tests

```powershell
pip install -r requirements-light.txt pytest
pytest -q
```

17 tests cover OCR typos, strength mismatch, synonyms, abstention,
close calls, expiry parsing, same-salt alternatives and suggestions.

## Requirements note

The code imports `google.genai`, which is the **`google-genai`**
package (not the older `google-generativeai`), and **`httpx`**
(not `httpx2` — that import crashed the original version).
