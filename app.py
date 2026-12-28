"""PRD Review Panel: Streamlit UI."""
import html
from pathlib import Path

import streamlit as st

import ui
from llm import MODEL, find_key
from review import PANEL, TONES, ai_review, checklist, offline_review, readiness, to_markdown

ui.setup("PRD Review Panel", ":material/fact_check:")
SAMPLE = (Path(__file__).parent / "sample_prd.md").read_text(encoding="utf-8")

with st.sidebar:
    ui.brand("PRD Review Panel", "Cross-functional review of a product spec")
    ui.label("Model")
    key = st.text_input("Gemini API key", type="password", label_visibility="collapsed",
                        placeholder="Gemini API key (optional)",
                        help="Without a key, a rule-based review runs offline.") or find_key()
    st.html(ui.tag(f"Gemini · {MODEL}", "accent") if key else ui.tag("Offline rule-based review", "secondary"))
    ui.label("Review style")
    tone = st.selectbox("Review style", list(TONES), index=list(TONES).index("Direct"), label_visibility="collapsed")
    ui.label("Reviewers")
    for name, focus in PANEL.items():
        st.html(f'<div style="margin-bottom:.6rem"><div style="font-weight:500;font-size:.875rem">{name}</div>'
                f'<div class="ui-muted" style="font-size:.8rem">{focus}</div></div>')

ui.header("Product toolkit", "PRD Review Panel",
          "Submit a product requirements document and receive structured feedback from engineering, design, "
          "data science, finance and legal, with a readiness score and the actions to take before review.")

with st.container(border=True):
    prd = st.text_area("Product requirements document", value=SAMPLE, height=280)
    if st.button("Run review", type="primary", icon=":material/play_arrow:", disabled=not prd.strip()):
        try:
            with st.spinner("Reviewing document..."):
                st.session_state.result = ai_review(prd, key, tone or "Direct") if key else offline_review(prd)
        except Exception as exc:  # network, quota or malformed response
            st.error(f"The model request failed ({type(exc).__name__}). Showing the offline review instead.")
            st.session_state.result = offline_review(prd)
        st.session_state.found, st.session_state.is_sample = checklist(prd), False

if "result" not in st.session_state:  # first visit: show the sample review
    st.session_state.result, st.session_state.found, st.session_state.is_sample = offline_review(SAMPLE), checklist(SAMPLE), True

result, found = st.session_state.result, st.session_state.found
score = readiness(result)
covered = sum(found.values())
weakest = min(result["panel"], key=lambda p: p["score"])

ui.section("Assessment", "Sample document" if st.session_state.is_sample else "Your document")
ui.metrics([
    ("Readiness score", f"{score} / 100", "Average reviewer score"),
    ("Sections covered", f"{covered} / {len(found)}", "Core PRD sections present"),
    ("Weakest area", weakest["reviewer"], f"Scored {weakest['score']} / 5"),
    ("Actions", str(len(result["actions"])), "To complete before review"),
], key="kpi")

left, right = st.columns([3, 2], gap="medium")
with left, st.container(border=True):
    st.markdown("**Recommended actions**")
    for i, action in enumerate(result["actions"], 1):
        st.markdown(f"{i}. {action}")
    st.download_button("Export as Markdown", to_markdown(result, found), "prd-review.md", icon=":material/download:")
with right, st.container(border=True):
    st.markdown("**Section coverage**")
    ui.tags([(s, "ok" if ok else "bad") for s, ok in found.items()])
    st.caption(result["summary"])

ui.section("Reviewer feedback", "Scores out of 5")
for p in result["panel"]:
    kind = "ok" if p["score"] >= 4 else "bad" if p["score"] <= 2 else "secondary"
    with st.container(border=True):
        name_col, body_col = st.columns([1, 3], gap="large")
        with name_col:
            st.html(f'<div style="font-weight:600;margin-bottom:6px">{html.escape(p["reviewer"])}</div>'
                    + ui.tag(f"{p['score']} / 5", kind))
            st.progress(p["score"] / 5)
        with body_col:
            st.markdown(p["assessment"])
            st.html(f"<div class='ui-muted'><b>Concern:</b> {html.escape(p['concern'])}<br>"
                    f"<b>Question for the review:</b> {html.escape(p['question'])}</div>")
