"""PRD Review Panel: Streamlit UI."""
import html
from pathlib import Path

import streamlit as st

import ui
from llm import MODEL, find_key
from review import PANEL, TONES, ai_review, checklist, offline_review, readiness, to_markdown

ui.setup("PRD Review Panel", ":material/fact_check:", accent="teal")
SAMPLE = (Path(__file__).parent / "sample_prd.md").read_text(encoding="utf-8")
ICONS = {"Engineering": "engineering", "Design": "palette", "Data Science": "query_stats",
         "Finance": "payments", "Legal & Trust": "gavel"}
key = find_key()

with st.sidebar:
    ui.brand("PRD Review Panel", "Cross-functional review of a product spec", icon="fact_check")
    ui.label("Status")
    ui.ai_status(bool(key), MODEL, "Rule-based review, no API key configured.")
    ui.label("The panel")
    for name, focus in PANEL.items():
        st.html(f'<div style="display:flex;gap:10px;margin-bottom:.7rem">'
                f'<span class="ms" style="font-size:18px;color:var(--a600)">{ICONS.get(name, "person")}</span>'
                f'<div><div style="font-weight:500;font-size:.875rem">{name}</div>'
                f'<div class="ui-muted" style="font-size:.78rem">{focus}</div></div></div>')

ui.header("Product toolkit", "PRD Review Panel",
          "Paste a product requirements document and get structured feedback from engineering, design, "
          "data science, finance and legal, with a readiness score and the actions to take before review.",
          icon="fact_check", tags=[("5 reviewers", "accent"), ("Readiness score", "accent"),
                                   ("Markdown export", "accent")])

ui.step(1, "Paste your PRD", "A sample is filled in so you can try it straight away")
with st.container(border=True):
    prd = st.text_area("Product requirements document", value=SAMPLE, height=260, label_visibility="collapsed")

ui.step(2, "Run the review")
with st.container(border=True):
    style_col, button_col = st.columns([2, 1], vertical_alignment="bottom")
    tone = style_col.selectbox("Review style", list(TONES), index=list(TONES).index("Direct"),
                               help="How hard the reviewers push. Used in AI mode.")
    run = button_col.button("Run review", type="primary", icon=":material/play_arrow:",
                            disabled=not prd.strip(), width="stretch")
    if run:
        try:
            with st.spinner("Reviewing document..."):
                st.session_state.result = ai_review(prd, key, tone or "Direct") if key else offline_review(prd)
        except Exception as exc:  # network, quota or malformed response
            st.error(f"The model request failed ({type(exc).__name__}). Showing the rule-based review instead.")
            st.session_state.result = offline_review(prd)
        st.session_state.found, st.session_state.is_sample = checklist(prd), False

if "result" not in st.session_state:  # first visit: show the sample review
    st.session_state.result, st.session_state.found, st.session_state.is_sample = offline_review(SAMPLE), checklist(SAMPLE), True

result, found = st.session_state.result, st.session_state.found
score = readiness(result)
covered = sum(found.values())
weakest = min(result["panel"], key=lambda p: p["score"])

ui.step(3, "Read the assessment", "Sample document" if st.session_state.is_sample else "Your document")
ui.metrics([
    ("Readiness score", f"{score} / 100", "Average reviewer score", "speed"),
    ("Sections covered", f"{covered} / {len(found)}", "Core PRD sections present", "checklist"),
    ("Weakest area", weakest["reviewer"], f"Scored {weakest['score']} / 5", ICONS.get(weakest["reviewer"], "warning")),
    ("Actions", str(len(result["actions"])), "To complete before review", "task_alt"),
])

left, right = st.columns([3, 2], gap="medium")
with left, st.container(border=True):
    st.markdown("**Recommended actions**")
    for i, action in enumerate(result["actions"], 1):
        st.markdown(f"{i}. {action}")
    st.download_button("Export as Markdown", to_markdown(result, found), "prd-review.md", icon=":material/download:")
with right, st.container(border=True):
    st.markdown("**Section coverage**")
    ui.tags([(("✓ " if ok else "✗ ") + s, "ok" if ok else "bad") for s, ok in found.items()])
    st.caption(result["summary"])

ui.section("Reviewer feedback", "Scores out of 5", icon="forum")
for p in result["panel"]:
    kind = "ok" if p["score"] >= 4 else "bad" if p["score"] <= 2 else "warn"
    with st.container(border=True):
        name_col, body_col = st.columns([1, 3], gap="large")
        with name_col:
            st.html(f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">'
                    f'<span class="ms" style="font-size:20px;color:var(--a600)">{ICONS.get(p["reviewer"], "person")}</span>'
                    f'<span style="font-weight:600">{html.escape(p["reviewer"])}</span></div>'
                    + ui.tag(f"{p['score']} / 5", kind))
            st.progress(p["score"] / 5)
        with body_col:
            st.markdown(p["assessment"])
            st.html(f"<div class='ui-muted'><b>Concern:</b> {html.escape(p['concern'])}<br>"
                    f"<b>Question for the review:</b> {html.escape(p['question'])}</div>")
