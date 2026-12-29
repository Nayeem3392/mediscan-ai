"""Tests for the pure matching logic (no network, no Streamlit)."""

from mediscan.matching import (
    escape_ilike,
    meaningful_chunks,
    rank_medicines,
)

ROWS = [
    {"name": "Augmentin 625 Duo Tablet", "composition1": "Amoxycillin (500mg)",
     "composition2": "Clavulanic Acid (125mg)", "manufacturer": "GSK",
     "pack_size": "strip of 10 tablets"},
    {"name": "Azithral 500 Tablet", "composition1": "Azithromycin (500mg)",
     "composition2": "", "manufacturer": "Alembic", "pack_size": "strip of 5"},
    {"name": "Allegra 120mg Tablet", "composition1": "Fexofenadine (120mg)",
     "composition2": "", "manufacturer": "Sanofi", "pack_size": "strip of 10"},
]


def test_exact_brand_matches_first():
    results = rank_medicines(ROWS, "Augmentin 625 Duo")
    assert results and results[0].name.startswith("Augmentin")
    assert "Amoxycillin" in results[0].composition


def test_blurry_ocr_still_matches():
    results = rank_medicines(ROWS, "AZITHRAL 5OO TABIET exp 2027 batch xyz")
    assert results and results[0].name.startswith("Azithral")


def test_generic_words_alone_do_not_match():
    # "tablet" appears on every strip — it must never identify a medicine.
    assert rank_medicines(ROWS, "tablet strip of 10") == []


def test_chunks_drop_stop_words_and_sort_longest_first():
    chunks = meaningful_chunks("Allegra 120mg Tablet strip")
    assert "tablet" not in chunks and "strip" not in chunks
    assert chunks == sorted(chunks, key=len, reverse=True)


def test_ilike_wildcards_are_escaped():
    assert escape_ilike("50%_x") == r"50\%\_x"


def test_duplicates_are_removed():
    results = rank_medicines(ROWS + ROWS, "Allegra")
    names = [r.name for r in results]
    assert len(names) == len(set(names))


# ------------------------------------------------------------- v3 accuracy
from datetime import date

from mediscan.matching import (
    assess, extract_strengths, find_alternatives, normalise_ocr,
    parse_expiry, suggest_names,
)
from mediscan.services import load_sample_rows, search_sample_data

SAMPLE = list(load_sample_rows())


def test_sample_expanded_to_300_common_medicines():
    assert len(SAMPLE) == 300
    names = " ".join(r["name"].lower() for r in SAMPLE)
    for expected in ("dolo 650", "cetirizine", "pantop", "glycomet"):
        assert expected in names


def test_ocr_confusion_normalisation():
    assert normalise_ocr("d0lo 65O") == "dolo 650"
    assert normalise_ocr("AZITHRAL 5OO") == "azithral 500"
    assert normalise_ocr("rnontelukast") == "montelukast"


def test_ocr_typos_still_match_right_medicine():
    result = search_sample_data("d0lo 65O tablet")
    assert result.candidates[0].name.startswith("Dolo 650")
    result = search_sample_data("AZITHRAL 5OO TABIET")
    assert result.candidates[0].name.startswith("Azithral")


def test_strength_mismatch_is_penalised():
    rows = [
        {"name": "Dolo 650 Tablet", "composition1": "Paracetamol (650mg)",
         "composition2": "", "manufacturer": "Micro Labs", "pack_size": ""},
        {"name": "Calpol 500mg Tablet", "composition1": "Paracetamol (500mg)",
         "composition2": "", "manufacturer": "GSK", "pack_size": ""},
    ]
    result = assess(rows, "paracetamol 650")
    assert result.candidates[0].name.startswith("Dolo")
    calpol = [c for c in result.candidates if c.name.startswith("Calpol")]
    if calpol:
        assert any("Strength does NOT match" in r for r in calpol[0].reasons)


def test_extract_strengths_bare_number_means_mg():
    assert (650.0, "mg") in extract_strengths("Dolo 650")
    assert (120.0, "mg") in extract_strengths("Allegra 120mg")


def test_synonym_acetaminophen_finds_paracetamol():
    result = search_sample_data("acetaminophen 500")
    assert result.candidates
    assert "paracetamol" in result.candidates[0].composition.lower()


def test_abstains_on_unknown_and_generic_text():
    assert search_sample_data("xyzunknownmedicine").abstained
    assert search_sample_data("tablet strip of 10").abstained


def test_close_call_forces_confirmation():
    result = search_sample_data("Paracetamol")
    assert result.close_call and not result.confident


def test_expiry_parse_expired_soon_and_batch():
    info = parse_expiry("EXP 01/2026 Batch ABC123", today=date(2026, 12, 29))
    assert info.expired and info.batch == "ABC123"
    info = parse_expiry("Expiry: Dec 2027", today=date(2026, 12, 29))
    assert not info.expired and not info.expires_soon
    info = parse_expiry("EXP 02/2027", today=date(2026, 12, 29))
    assert info.expires_soon
    assert parse_expiry("no date here").expiry is None


def test_same_salt_alternatives():
    dolo = search_sample_data("Dolo 650").candidates[0]
    alternatives = find_alternatives(SAMPLE, dolo)
    assert alternatives
    assert all("paracetamol" in a.composition.lower() for a in alternatives)
    assert dolo.name not in [a.name for a in alternatives]


def test_typed_suggestions():
    suggestions = suggest_names(SAMPLE, "dolo")
    assert any(s.startswith("Dolo") for s in suggestions)
