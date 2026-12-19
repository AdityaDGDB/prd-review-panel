"""PRD Review Panel: Streamlit UI."""
from pathlib import Path

import streamlit as st

import ui
from llm import MODEL, find_key
from review import PANEL, TONES, ai_review, checklist, offline_review, readiness, to_markdown

ui.setup("PRD Review Panel", ":material/fact_check:")
SAMPLE = (Path(__file__).parent / "sample_prd.md").read_text(encoding="utf-8")

with st.sidebar:
    ui.brand("PRD Review Panel", "Cross-functional review of a product spec, before the meeting.")
    st.write("")
    key = st.text_input("Gemini API key", type="password", help="Optional. Without a key, a rule-based review runs offline.") or find_key()
    tone = st.segmented_control("Review style", list(TONES), default="Direct")
    st.markdown(ui.tag(f"Gemini · {MODEL}") if key else ui.tag("Offline rule-based review", "neutral"), unsafe_allow_html=True)
    ui.section("Reviewers")
    for name, focus in PANEL.items():
        st.markdown(f"**{name}**  \n<span class='ui-muted'>{focus}</span>", unsafe_allow_html=True)

ui.header("Product toolkit", "PRD Review Panel",
          "Submit a product requirements document and receive structured feedback from engineering, design, "
          "data science, finance and legal, with a readiness score and the actions to take before review.")

prd = st.text_area("Product requirements document", value=SAMPLE, height=300)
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

ui.section("Assessment" + (" · sample document" if st.session_state.is_sample else ""))
left, right = st.columns([1, 2], gap="large")
with left, st.container(border=True):
    st.metric("Readiness score", f"{score} / 100")
    st.progress(score / 100)
    st.caption(result["summary"])
with right, st.container(border=True):
    st.markdown("**Recommended actions**")
    for i, action in enumerate(result["actions"], 1):
        st.markdown(f"{i}. {action}")
    st.download_button("Export as Markdown", to_markdown(result, found), "prd-review.md", icon=":material/download:")

ui.section("Section coverage")
st.markdown(" ".join(ui.tag(s, "ok" if ok else "bad") for s, ok in found.items()), unsafe_allow_html=True)

ui.section("Reviewer feedback")
for p in result["panel"]:
    with st.container(border=True):
        name_col, body_col = st.columns([1, 3], gap="large")
        with name_col:
            st.markdown(f"**{p['reviewer']}**")
            st.markdown(f"<span class='ui-muted'>Score {p['score']} / 5</span>", unsafe_allow_html=True)
            st.progress(p["score"] / 5)
        with body_col:
            st.markdown(p["assessment"])
            st.markdown(f"<span class='ui-muted'><b>Concern:</b> {p['concern']}<br><b>Question for the review:</b> {p['question']}</span>",
                        unsafe_allow_html=True)
