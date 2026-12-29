# Changelog

## 3.0.0 — accuracy first + Gen Z UI (29 Dec 2026)
- **Why answers were wrong:** v2 scored only the medicine name with one
  similarity number — wrong strengths, OCR confusions (0/O, 5/S) and
  shared generic words could rank the wrong strip first, and anything
  above 60% was shown as a match with no abstention.
- **Matching engine v3:** OCR-confusion normalisation, strength
  extraction with exact-match bonus and wrong-strength penalty,
  dosage-form handling, token+trigram+RapidFuzz blend,
  composition/manufacturer evidence, synonym map
  (acetaminophen = paracetamol), calibrated confidence, honest
  "not sure" abstention, close-call detection forcing confirmation.
- **OCR:** preprocessing (upscale, grayscale, contrast, sharpen),
  confidence-ranked lines, photo-quality tips, expiry/batch detection
  with expired/expires-soon warnings.
- **Search:** multi-token + composition Supabase queries, local rerank;
  demo sample expanded 39 -> 300 common medicines (verbatim rows from
  the owner's own CSV).
- **Features:** same-salt alternatives, favourites, scan history,
  typed-search suggestions, structured grounded explanations.
- **UI:** Gen Z mint/cream identity — "Dawai ka scene clear", stickers,
  marquee, bento steps, neo-brutalist buttons, Hinglish microcopy.
- **Tests:** 17 passing (OCR typos, strength mismatch, synonyms,
  abstention, expiry parsing, alternatives, suggestions) + Streamlit
  AppTest smoke test.

## 2.0.1 — demo sample fix (27 Dec 2026)
- **Demo sample grew from 30 to 39 medicines:** added everyday names
  people actually try first — Paracetamol Tablet, Calpol 500mg, Dolo 650,
  Crocin Advance, Cetirizine 10mg, Brufen 400, Combiflam, Pantop 40 and
  Glycomet 500 SR. All nine rows are copied verbatim from the user's own
  medicine database; nothing else changed.
- **Verified:** all 6 tests still pass, and "Paracetamol" now returns
  Paracetamol Tablet at 100% match in demo mode.

## 2.0.0 — professional rebuild
- **Fixed crash bugs:** `httpx2` import (package is `httpx`) and
  `google-generativeai` in requirements (code needs `google-genai`).
- **New UI:** branded hero, 3-step guide, result card with manufacturer,
  pack size and match-confidence, mobile-friendly layout.
- **Type-the-name search** added alongside camera and upload.
- **Confirm-the-match:** top candidates are shown for the user to verify
  instead of silently picking one.
- **Safer matching:** generic label words (tablet, strip, exp…) can no
  longer cause a match; LIKE wildcards in OCR text are escaped.
- **Demo mode:** runs with no API keys using a bundled sample dataset.
- **Fast, resilient start:** OCR loads lazily; missing keys / service
  failures show friendly messages instead of tracebacks.
- Voice toggle, downloadable explanation, session history.
- Modular package (`mediscan/`), unit tests, proper `.gitignore`,
  secrets template, Streamlit theme config, full README.
