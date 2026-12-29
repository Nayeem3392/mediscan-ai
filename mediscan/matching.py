"""Pure text-matching logic: OCR text in, ranked medicines out (v3).

Why v2 gave wrong answers
--------------------------
1. It scored only the medicine *name* with a single token-set similarity.
   A wrong strength (Dolo 650 vs a 500 mg paracetamol) or a shared
   generic word could push the wrong strip to the top.
2. OCR confusions (0/O, 1/l, 5/S, 8/B, rn/m) were never normalised.
3. No abstention: anything above 60 looked like a match, and close
   calls were not flagged, so a coin-flip looked confident.

v3: OCR-confusion normalisation, strength bonus/penalty, dosage-form
handling, token+trigram+rapidfuzz blend, composition/manufacturer
evidence, synonym map, calibrated confidence, honest abstention, and
close-call detection forcing confirm-the-match. No Streamlit/network.
"""

from __future__ import annotations

import calendar
import re
from dataclasses import dataclass, field
from datetime import date

try:
    from rapidfuzz import fuzz

    def _fuzz(a: str, b: str) -> float:
        return float(fuzz.token_set_ratio(a, b))

    def _fuzz_partial(a: str, b: str) -> float:
        return float(fuzz.partial_ratio(a, b))

except ImportError:  # pragma: no cover
    from difflib import SequenceMatcher

    def _fuzz(a: str, b: str) -> float:
        return SequenceMatcher(None, a, b).ratio() * 100

    def _fuzz_partial(a: str, b: str) -> float:
        return SequenceMatcher(None, a, b).ratio() * 100

STOP_WORDS = {
    "tablet", "tablets", "capsule", "capsules", "syrup", "injection",
    "cream", "ointment", "drops", "suspension", "solution", "powder",
    "strip", "bottle", "mg", "ml", "gm", "ip", "bp", "usp", "rx",
    "the", "and", "for", "with", "use", "only", "keep", "out", "reach",
    "children", "store", "below", "expiry", "batch", "mfg", "exp",
    "manufactured", "marketed", "india", "ltd", "limited", "pharma",
    "pharmaceuticals", "laboratories", "healthcare", "price", "mrp",
    "incl", "taxes", "schedule", "warning", "caution", "dose", "dosage",
}
FORMS = {
    "tablet": "tablet", "tablets": "tablet", "tab": "tablet",
    "capsule": "capsule", "capsules": "capsule", "cap": "capsule",
    "syrup": "syrup", "suspension": "suspension", "drops": "drops",
    "cream": "cream", "ointment": "ointment", "gel": "gel",
    "injection": "injection", "inhaler": "inhaler", "powder": "powder",
    "solution": "solution", "lotion": "lotion", "spray": "spray",
}
SYNONYMS: dict[str, str] = {
    "acetaminophen": "paracetamol", "tylenol": "paracetamol",
    "amoxicillin": "amoxycillin", "amoxycillin": "amoxicillin",
    "clavulanate": "clavulanic", "cetrizine": "cetirizine",
    "pantoprazol": "pantoprazole", "azithromicin": "azithromycin",
    "metformine": "metformin", "salbutamol": "albuterol",
    "albuterol": "salbutamol", "frusemide": "furosemide",
    "furosemide": "frusemide", "lignocaine": "lidocaine",
    "lidocaine": "lignocaine",
}
_OCR_FIXES = [(re.compile(r"rn"), "m"), (re.compile(r"^cl(?=[a-z])"), "d")]


def normalise_ocr(text: str) -> str:
    """Fix OCR confusions: d0lo->dolo, 65O->650, rnontelukast->montelukast."""
    out: list[str] = []
    for token in re.findall(r"[A-Za-z0-9]+", text or ""):
        low = token.lower()
        letters = sum(c.isalpha() for c in low)
        digits = sum(c.isdigit() for c in low)
        if letters and digits:
            if letters >= digits and not low[0].isdigit():
                low = (low.replace("0", "o").replace("1", "l")
                          .replace("5", "s").replace("8", "b"))
            else:
                low = (low.replace("o", "0").replace("l", "1")
                          .replace("i", "1").replace("s", "5")
                          .replace("b", "8"))
        elif letters:
            for pattern, repl in _OCR_FIXES:
                low = pattern.sub(repl, low, count=1)
        out.append(low)
    return " ".join(out)


def tokenise(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", normalise_ocr(text))


_STRENGTH_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(mg|mcg|g|gm|ml|iu|%)\b", re.I)
_BARE_NUMBER_RE = re.compile(r"\b(\d{2,4})\b")


def extract_strengths(text: str) -> set[tuple[float, str]]:
    normalised = normalise_ocr(text)
    strengths = {
        (float(v), "g" if u in ("g", "gm") else u)
        for v, u in _STRENGTH_RE.findall(normalised)
    }
    if not strengths:  # "Dolo 650" / "Augmentin 625" means mg on Indian strips
        for value in _BARE_NUMBER_RE.findall(normalised):
            if 10 <= float(value) <= 2000:
                strengths.add((float(value), "mg"))
    return strengths


def extract_forms(text: str) -> set[str]:
    return {FORMS[t] for t in tokenise(text) if t in FORMS}


def meaningful_chunks(text: str, max_ngram: int = 4) -> list[str]:
    tokens = [t for t in tokenise(text) if t not in STOP_WORDS and not t.isdigit()]
    chunks: set[str] = {t for t in tokens if len(t) > 2}
    for size in range(2, max_ngram + 1):
        for i in range(len(tokens) - size + 1):
            chunks.add(" ".join(tokens[i : i + size]))
    expanded = set(chunks)
    for chunk in chunks:
        for word in chunk.split():
            if word in SYNONYMS:
                expanded.add(chunk.replace(word, SYNONYMS[word]))
    return sorted(expanded, key=len, reverse=True)


def _trigrams(text: str) -> set[str]:
    padded = f"  {text} "
    return {padded[i : i + 3] for i in range(len(padded) - 2)}


def _trigram_similarity(a: str, b: str) -> float:
    ta, tb = _trigrams(a), _trigrams(b)
    return 200.0 * len(ta & tb) / (len(ta) + len(tb)) if ta and tb else 0.0


@dataclass
class Medicine:
    name: str
    composition1: str = ""
    composition2: str = ""
    manufacturer: str = ""
    pack_size: str = ""
    score: float = field(default=0.0)
    reasons: list[str] = field(default_factory=list)

    @classmethod
    def from_row(cls, row: dict) -> "Medicine":
        return cls(
            name=(row.get("name") or "").strip(),
            composition1=(row.get("composition1") or "").strip(),
            composition2=(row.get("composition2") or "").strip(),
            manufacturer=(row.get("manufacturer") or "").strip(),
            pack_size=(row.get("pack_size") or "").strip(),
        )

    @property
    def composition(self) -> str:
        parts = [p for p in (self.composition1, self.composition2) if p]
        return ", ".join(parts) if parts else "Not listed"

    @property
    def salts(self) -> set[str]:
        text = _STRENGTH_RE.sub(" ", normalise_ocr(self.composition))
        return {t for t in re.findall(r"[a-z]+", text)
                if len(t) > 3 and t not in STOP_WORDS}


def _name_tokens(name: str) -> list[str]:
    return [t for t in tokenise(name) if t not in STOP_WORDS and not t.isdigit()]


def score_medicine(medicine: Medicine, query_text: str,
                   chunks: list[str] | None = None) -> tuple[float, list[str]]:
    if chunks is None:
        chunks = meaningful_chunks(query_text)
    name_tokens = _name_tokens(medicine.name)
    if not name_tokens or not chunks:
        return 0.0, []
    clean_name = " ".join(name_tokens)
    query_tokens = {t for c in chunks for t in c.split()}
    reasons: list[str] = []
    score = (0.45 * max(_fuzz(clean_name, c) for c in chunks)
             + 0.30 * max(_fuzz_partial(clean_name, c) for c in chunks)
             + 0.25 * max(_trigram_similarity(clean_name, c) for c in chunks))
    brand = name_tokens[0]
    if len(brand) >= 4 and brand in query_tokens:
        score = max(score, 90.0)
        reasons.append(f"Brand name “{brand}” read clearly")
    elif len(brand) >= 5 and any(_fuzz(brand, t) >= 86
                                 for t in query_tokens if len(t) >= 4):
        score = max(score, 82.0)
        reasons.append(f"Brand name looks like “{brand}” (OCR may be blurry)")
    salt_hits = medicine.salts & query_tokens
    for token in list(query_tokens):
        if token in SYNONYMS and SYNONYMS[token] in medicine.salts:
            salt_hits.add(SYNONYMS[token])
    if salt_hits:
        score += min(8.0, 4.0 * len(salt_hits))
        reasons.append("Salt matched: " + ", ".join(sorted(salt_hits)))
    maker = {t for t in tokenise(medicine.manufacturer)
             if t not in STOP_WORDS and len(t) > 3}
    if maker & query_tokens:
        score += 4.0
        reasons.append("Manufacturer name matched")
    q_strengths = extract_strengths(query_text)
    m_strengths = (extract_strengths(medicine.name)
                   | extract_strengths(medicine.composition))
    if q_strengths and m_strengths:
        if q_strengths & m_strengths:
            score += 8.0
            reasons.append("Strength matched exactly")
        elif {u for _, u in q_strengths} & {u for _, u in m_strengths}:
            score -= 25.0
            reasons.append("⚠️ Strength does NOT match what was read")
    if salt_hits and q_strengths and (q_strengths & m_strengths):
        # Generic-name search ("paracetamol 650") identifies by salt+strength
        # even when the brand word itself was never read.
        score = max(score, 88.0)
        reasons.append("Salt + strength identify this medicine")
    elif salt_hits:
        score = max(score, 74.0)
    q_forms, m_forms = (extract_forms(query_text),
                        extract_forms(medicine.name + " " + medicine.pack_size))
    if q_forms and m_forms:
        if q_forms & m_forms:
            score += 3.0
        else:
            score -= 8.0
            reasons.append("⚠️ Form (tablet/syrup/…) differs")
    # Calibration: reserve 98-100 for an exact full-name read; everything
    # else caps at 97 so bonuses cannot saturate close calls into ties.
    exact_name = set(name_tokens) <= query_tokens and len(name_tokens) >= 2
    cap = 100.0 if exact_name else 97.0
    return max(0.0, min(cap, score)), reasons


ABSTAIN_THRESHOLD = 55.0
CONFIDENT_THRESHOLD = 85.0
CLOSE_CALL_GAP = 7.0


@dataclass
class MatchAssessment:
    candidates: list[Medicine]
    confident: bool
    close_call: bool
    abstained: bool
    message: str


def rank_medicines(rows: list[dict], query_text: str, limit: int = 5,
                   threshold: float = ABSTAIN_THRESHOLD) -> list[Medicine]:
    chunks = meaningful_chunks(query_text)
    if not chunks:
        return []
    seen: dict[str, Medicine] = {}
    for row in rows:
        med = Medicine.from_row(row)
        if not med.name:
            continue
        med.score, med.reasons = score_medicine(med, query_text, chunks)
        key = med.name.lower()
        if key not in seen or med.score > seen[key].score:
            seen[key] = med
    ranked = sorted(seen.values(), key=lambda m: m.score, reverse=True)
    return [m for m in ranked if m.score >= threshold][:limit]


def assess(rows: list[dict], query_text: str, limit: int = 5) -> MatchAssessment:
    candidates = rank_medicines(rows, query_text, limit=limit)
    if not candidates:
        return MatchAssessment([], False, False, True,
            "Not sure — no medicine matched clearly enough. Try a sharper "
            "photo, type the name, or show it to a pharmacist.")
    top = candidates[0]
    close = len(candidates) > 1 and top.score - candidates[1].score <= CLOSE_CALL_GAP
    confident = top.score >= CONFIDENT_THRESHOLD and not close
    message = ("Close call — two medicines look similar. Please confirm "
               "which strip is yours." if close else
               "Strong match." if confident else
               "Possible match — please confirm it is your medicine.")
    return MatchAssessment(candidates, confident, close, False, message)


def find_alternatives(rows: list[dict], medicine: Medicine,
                      limit: int = 4) -> list[Medicine]:
    salts = medicine.salts
    if not salts:
        return []
    out, seen = [], {medicine.name.lower()}
    for row in rows:
        med = Medicine.from_row(row)
        key = med.name.lower()
        if not med.name or key in seen:
            continue
        shared = salts & med.salts
        if shared and len(shared) >= max(1, len(salts) - 1):
            med.score = 100.0 * len(shared) / len(salts)
            med.reasons = ["Same salt: " + ", ".join(sorted(shared))]
            seen.add(key)
            out.append(med)
    return sorted(out, key=lambda m: m.score, reverse=True)[:limit]


def suggest_names(rows: list[dict], prefix: str, limit: int = 8) -> list[str]:
    needle = normalise_ocr(prefix).strip()
    if len(needle) < 2:
        return []
    starts, contains, seen = [], [], set()
    for row in rows:
        name = (row.get("name") or "").strip()
        low = name.lower()
        if not name or low in seen:
            continue
        seen.add(low)
        (starts if low.startswith(needle) else
         contains if needle in low else []).append(name) \
            if low.startswith(needle) or needle in low else None
    return (starts + contains)[:limit]


_MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
           "jul": 7, "aug": 8, "sep": 9, "sept": 9, "oct": 10,
           "nov": 11, "dec": 12}
_EXPIRY_RE = re.compile(
    r"(?:exp(?:iry)?|use\s*by|best\s*before)[^0-9a-z]{0,6}"
    r"(?:(\d{1,2})[/\-\s])?"
    r"(\d{1,2}|jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)"
    r"[/\-\s](\d{2,4})", re.I)
_BATCH_RE = re.compile(r"batch[^a-z0-9]{0,4}([a-z0-9\-]{3,20})", re.I)


@dataclass
class ExpiryInfo:
    expiry: date | None
    batch: str | None
    expired: bool
    expires_soon: bool
    label: str


def parse_expiry(text: str, today: date | None = None) -> ExpiryInfo:
    today = today or date.today()
    batch_m = _BATCH_RE.search(text or "")
    batch = batch_m.group(1).upper() if batch_m else None
    match = _EXPIRY_RE.search(text or "")
    if not match:
        return ExpiryInfo(None, batch, False, False, "Expiry date not read")
    day_s, month_s, year_s = match.groups()
    month = _MONTHS.get(month_s.lower()) if month_s.isalpha() else int(month_s)
    year = int(year_s) + (2000 if int(year_s) < 100 else 0)
    if not month or not 1 <= month <= 12 or not 2020 <= year <= 2040:
        return ExpiryInfo(None, batch, False, False, "Expiry date unclear")
    last = calendar.monthrange(year, month)[1]
    day = int(day_s) if day_s and int(day_s) <= last else last
    expiry = date(year, month, day)
    expired = expiry < today
    soon = not expired and (expiry - today).days <= 90
    label = f"Expiry: {expiry.strftime('%b %Y')}"
    if expired:
        label += " — EXPIRED, do not use"
    elif soon:
        label += " — expires soon"
    return ExpiryInfo(expiry, batch, expired, soon, label)


def escape_ilike(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
