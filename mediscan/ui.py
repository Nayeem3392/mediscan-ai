"""Presentation layer: Gen Z theme, hero, cards (v3).

Identity: bright mint/cream daylight, lime + pink + violet stickers,
chunky type, Hinglish microcopy, neo-brutalist hard-shadow buttons.
Different from AsliPay (dark neon), HaqSetu (cream/saffron) and
MaskVault (teal-black): MediScan is the fresh mint pharmacy look.
"""

from __future__ import annotations

from html import escape

import streamlit as st

from .matching import Medicine

CSS = """
<style>
:root{
  --ink:#14231c; --muted:#4c6156; --mint:#e9f9ef; --cream:#fffdf4;
  --lime:#b6f34c; --pink:#ff7ac3; --violet:#8b7bff; --teal:#0a9d7a;
  --amber:#b45309; --amber-soft:#fff3d6; --red:#dc2626; --red-soft:#ffe4e4;
}
#MainMenu, footer, header{visibility:hidden}
.stApp{
  background:
    radial-gradient(38rem 24rem at 8% -6rem, rgba(182,243,76,.55), transparent 60%),
    radial-gradient(34rem 22rem at 96% -4rem, rgba(255,122,195,.45), transparent 60%),
    radial-gradient(30rem 20rem at 50% 110%, rgba(139,123,255,.35), transparent 60%),
    linear-gradient(180deg,#fffdf4 0%,#e9f9ef 100%);
  color:var(--ink);
  font-family:"Segoe UI","Helvetica Neue",Arial,sans-serif;
}
[data-testid="stMain"]>div{padding-top:1.6rem;padding-bottom:2.5rem;max-width:50rem}
h1,h2,h3,p,label{font-family:inherit}

/* brand + hero */
.brand{display:flex;align-items:center;gap:.6rem;font-weight:900;font-size:1.05rem}
.brand-mark{display:inline-grid;place-items:center;width:2.4rem;height:2.4rem;
  border:3px solid var(--ink);border-radius:.8rem;background:var(--lime);
  box-shadow:4px 4px 0 var(--ink);font-size:1.15rem;transform:rotate(-4deg)}
.brand-ai{color:var(--teal)}
.hero{text-align:center;margin:1.4rem 0 1rem}
.stickers{display:flex;flex-wrap:wrap;gap:.5rem;justify-content:center;margin-bottom:.9rem}
.sticker{display:inline-block;border:2.5px solid var(--ink);border-radius:999px;
  padding:.22rem .8rem;font-size:.8rem;font-weight:800;box-shadow:3px 3px 0 var(--ink)}
.sticker.lime{background:var(--lime);transform:rotate(-2deg)}
.sticker.pink{background:var(--pink);color:#fff;transform:rotate(2deg)}
.sticker.violet{background:var(--violet);color:#fff;transform:rotate(-1deg)}
.hero h1{margin:0;font-size:clamp(2.4rem,7vw,3.8rem);font-weight:950;
  line-height:1.02;letter-spacing:-.03em}
.hero h1 .grad{background:linear-gradient(92deg,var(--teal),var(--violet),#ff4fa3);
  -webkit-background-clip:text;background-clip:text;color:transparent}
.hero-copy{max-width:34rem;margin:.9rem auto 0;color:var(--muted);
  font-size:1.02rem;line-height:1.65;font-weight:550}
.marquee{margin:1.1rem -1rem 1.3rem;padding:.5rem 0;background:var(--ink);color:#fff;
  font-weight:850;letter-spacing:.04em;text-align:center;transform:rotate(-1deg);
  border-top:3px solid var(--ink);border-bottom:3px solid var(--ink);
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.marquee span{color:var(--lime)}

/* bento steps */
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:.8rem;margin:0 0 1.5rem}
.step{border:3px solid var(--ink);border-radius:1.1rem;padding:1rem;
  box-shadow:5px 5px 0 var(--ink);background:#fff}
.step:nth-child(1){background:#eaffd9;transform:rotate(-.6deg)}
.step:nth-child(2){background:#ffe9f5;transform:rotate(.6deg)}
.step:nth-child(3){background:#e9e6ff;transform:rotate(-.6deg)}
.step-num{display:inline-grid;place-items:center;width:1.8rem;height:1.8rem;
  border:2.5px solid var(--ink);border-radius:50%;background:#fff;
  font-weight:900;margin-bottom:.5rem}
.step b{display:block;font-size:.98rem;margin-bottom:.2rem}
.step span{color:var(--muted);font-size:.87rem;line-height:1.5;font-weight:550}

/* controls */
[data-testid="stSelectbox"] label,[data-testid="stFileUploader"] label,
[data-testid="stCameraInput"] label,[data-testid="stTextInput"] label{
  color:var(--ink);font-weight:800}
[data-testid="stSelectbox"] div[data-baseweb="select"]>div,
[data-testid="stTextInput"] input{
  min-height:3.1rem;border:2.5px solid var(--ink)!important;border-radius:.9rem;
  background:#fff;font-weight:600}
[data-testid="stTabs"] [data-baseweb="tab-list"]{gap:.5rem;border-bottom:0}
[data-testid="stTabs"] button[data-baseweb="tab"]{
  height:3rem;padding:0 1.1rem;border:2.5px solid var(--ink);border-radius:999px;
  background:#fff;color:var(--ink);font-weight:850;box-shadow:3px 3px 0 var(--ink)}
[data-testid="stTabs"] button[aria-selected="true"]{background:var(--lime)}
[data-testid="stTabs"] [data-baseweb="tab-highlight"]{display:none}
[data-testid="stFileUploader"] section{
  border:3px dashed var(--teal);border-radius:1.1rem;background:#ffffffcc}
[data-testid="stCameraInput"] video,[data-testid="stImage"] img{border-radius:1rem}
.stButton>button,.stDownloadButton>button{
  min-height:3.1rem;border:3px solid var(--ink)!important;border-radius:999px;
  background:var(--lime);color:var(--ink)!important;font-weight:900;
  box-shadow:4px 4px 0 var(--ink);transition:transform .12s ease,box-shadow .12s ease}
.stButton>button:hover,.stDownloadButton>button:hover{
  transform:translate(-1px,-1px);box-shadow:6px 6px 0 var(--ink)}
.stButton>button:active{transform:translate(3px,3px);box-shadow:1px 1px 0 var(--ink)}
.stButton>button:focus-visible{outline:3px solid var(--violet);outline-offset:2px}

/* result */
.medicine-card{margin:1.2rem 0 .8rem;padding:1.5rem;border:3px solid var(--ink);
  border-radius:1.4rem;background:#fff;box-shadow:7px 7px 0 var(--ink)}
.medicine-name{font-size:1.55rem;font-weight:950;letter-spacing:-.02em;line-height:1.2}
.meta{display:flex;flex-wrap:wrap;gap:.45rem;margin:.8rem 0 1rem}
.pill{border:2px solid var(--ink);border-radius:999px;padding:.25rem .75rem;
  font-size:.8rem;font-weight:850;background:#eaffd9}
.pill.warn{background:var(--amber-soft);color:var(--amber)}
.pill.bad{background:var(--red-soft);color:var(--red)}
.fact{margin:.35rem 0;color:var(--muted);font-size:.95rem;line-height:1.55;font-weight:550}
.fact b{color:var(--ink)}
.reasons{margin:.6rem 0;padding:.8rem 1rem;border:2px dashed #9fc7ae;
  border-radius:.9rem;background:var(--mint);font-size:.9rem;line-height:1.7}
.explanation{margin-top:1rem;padding:1rem 1.1rem;border:2.5px solid var(--ink);
  border-radius:1rem;background:linear-gradient(135deg,#f2ffe0,#ffe9f5);
  font-size:.98rem;line-height:1.72;font-weight:550}
.notice{padding:.9rem 1.05rem;border:3px solid var(--ink);border-radius:1rem;
  background:var(--amber-soft);color:#6d4d0d;font-size:.92rem;line-height:1.6;
  margin-bottom:1rem;box-shadow:4px 4px 0 var(--ink);font-weight:600}
.expiry-bad{padding:1rem 1.1rem;border:3px solid var(--ink);border-radius:1rem;
  background:var(--red-soft);color:#7f1d1d;font-weight:850;margin:1rem 0;
  box-shadow:4px 4px 0 var(--ink)}
.expiry-soon{padding:1rem 1.1rem;border:3px solid var(--ink);border-radius:1rem;
  background:var(--amber-soft);color:#6d4d0d;font-weight:800;margin:1rem 0;
  box-shadow:4px 4px 0 var(--ink)}
.alt-card{border:2.5px solid var(--ink);border-radius:1rem;background:#fff;
  padding:.9rem 1rem;box-shadow:4px 4px 0 var(--ink);margin-bottom:.6rem}
.alt-card b{font-size:1rem}
.alt-card span{color:var(--muted);font-size:.88rem;font-weight:600}
.disclaimer{border:3px solid var(--ink);border-radius:1rem;background:#fff;
  padding:1rem 1.1rem;box-shadow:5px 5px 0 var(--ink);
  font-size:.9rem;line-height:1.65;font-weight:600}
[data-testid="stAlert"]{border-radius:1rem;border:2.5px solid var(--ink)}
@media (max-width:640px){
  [data-testid="stMain"]>div{padding:1.2rem .9rem 2rem}
  .steps{grid-template-columns:1fr}
  .medicine-card{padding:1.15rem}
  [data-testid="stTabs"] button[data-baseweb="tab"]{padding:0 .7rem;font-size:.85rem}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style>
"""


def apply_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def hero() -> None:
    st.markdown(
        """
        <div class="brand"><span class="brand-mark">💊</span>
          <span>MediScan <span class="brand-ai">AI</span> v3</span></div>
        <section class="hero">
          <div class="stickers">
            <span class="sticker lime">no guesswork, sirf match ✓</span>
            <span class="sticker pink">10 languages 🗣️</span>
            <span class="sticker violet">expiry check ⏳</span>
          </div>
          <h1>Dawai ka scene<br><span class="grad">clear. 💊</span></h1>
          <p class="hero-copy">Strip scan karo ya naam type karo — MediScan
          sahi medicine, uska salt aur simple explanation dega, tumhari
          language mein. Galat match lage toh hum bolenge, chhupayenge nahi.</p>
        </section>
        <div class="marquee">PARACETAMOL <span>✦</span> DOLO 650 <span>✦</span>
          AZITHRAL <span>✦</span> AUGMENTIN <span>✦</span> CETIRIZINE <span>✦</span>
          PANTOP <span>✦</span> METFORMIN <span>✦</span> ORS <span>✦</span></div>
        <div class="steps">
          <div class="step"><span class="step-num">1</span><b>📸 Scan / type</b>
            <span>Camera, photo upload, ya seedha naam likho.</span></div>
          <div class="step"><span class="step-num">2</span><b>🎯 Confirm match</b>
            <span>Close call hua toh hum confirm karne ko bolenge.</span></div>
          <div class="step"><span class="step-num">3</span><b>🔊 Samjho</b>
            <span>Simple explanation, voice ke saath, 10 languages mein.</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def demo_notice(sample_count: int) -> None:
    st.markdown(
        f'<div class="notice"><b>Demo mode 🎁</b> Database/AI keys nahi mile, '
        f"isliye search bundled sample ({sample_count} common medicines) se "
        "chal raha hai aur explanation basic hai. Full app ke liye keys "
        "<code>.streamlit/secrets.toml</code> mein daalo (README dekho).</div>",
        unsafe_allow_html=True,
    )


def expiry_banner(label: str, expired: bool, soon: bool, batch: str | None) -> None:
    batch_text = f" · Batch {escape(batch)}" if batch else ""
    if expired:
        st.markdown(
            f'<div class="expiry-bad">🚨 {escape(label)}{batch_text}. '
            "Expired dawai mat lo — pharmacist se confirm karo.</div>",
            unsafe_allow_html=True,
        )
    elif soon:
        st.markdown(
            f'<div class="expiry-soon">⏳ {escape(label)}{batch_text}. '
            "Jaldi khatam hone wali hai, date check kar lena.</div>",
            unsafe_allow_html=True,
        )
    elif "not read" not in label and "unclear" not in label:
        st.markdown(
            f'<div class="notice">✅ {escape(label)}{batch_text}</div>',
            unsafe_allow_html=True,
        )


def medicine_card(medicine: Medicine, explanation: str, confident: bool,
                  close_call: bool = False) -> None:
    if close_call:
        pill = (f'<span class="pill warn">👀 Close call — confirm karo · '
                f"{medicine.score:.0f}%</span>")
    elif confident:
        pill = f'<span class="pill">🎯 Strong match {medicine.score:.0f}%</span>'
    else:
        pill = (f'<span class="pill warn">🤔 Possible match '
                f"{medicine.score:.0f}% — confirm karo</span>")
    facts = [f'<p class="fact"><b>Contains (salt):</b> '
             f"{escape(medicine.composition)}</p>"]
    if medicine.manufacturer:
        facts.append(f'<p class="fact"><b>Made by:</b> '
                     f"{escape(medicine.manufacturer)}</p>")
    if medicine.pack_size:
        facts.append(f'<p class="fact"><b>Pack:</b> '
                     f"{escape(medicine.pack_size)}</p>")
    reasons = ""
    if medicine.reasons:
        items = "<br>".join(f"• {escape(r)}" for r in medicine.reasons)
        reasons = f'<div class="reasons"><b>Match kyun?</b><br>{items}</div>'
    # Explanation may contain **bold** section headings from the AI;
    # render via markdown inside the styled box using st.markdown parts.
    st.markdown(
        f"""
        <div class="medicine-card">
          <div class="medicine-name">{escape(medicine.name)}</div>
          <div class="meta">{pill}</div>
          {''.join(facts)}
          {reasons}
        </div>
        """,
        unsafe_allow_html=True,
    )
    # Explanation is markdown (bold section headings); render it inside
    # the styled box. It is generated from database facts only.
    st.markdown('<div class="explanation">', unsafe_allow_html=True)
    st.markdown(explanation)
    st.markdown("</div>", unsafe_allow_html=True)


def alternatives_section(alternatives: list[Medicine]) -> None:
    if not alternatives:
        return
    st.markdown("### 🔁 Same salt, other brands")
    st.caption(
        "Same active ingredient wali doosri brands — sirf jaankari ke liye. "
        "Brand badalna ho toh doctor/pharmacist se poochho."
    )
    for alt in alternatives:
        st.markdown(
            f'<div class="alt-card"><b>{escape(alt.name)}</b><br>'
            f"<span>{escape(alt.composition)}"
            f"{' · ' + escape(alt.manufacturer) if alt.manufacturer else ''}"
            "</span></div>",
            unsafe_allow_html=True,
        )


def disclaimer() -> None:
    st.markdown(
        '<div class="disclaimer">⚠️ <b>General information only.</b> '
        "MediScan AI doctor, prescription ya medicine label ka replacement "
        "nahi hai. Dawai lene se pehle hamesha doctor/pharmacist se confirm "
        "karo. Sirf scan result par kabhi dawai mat lo.</div>",
        unsafe_allow_html=True,
    )
