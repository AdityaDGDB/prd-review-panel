# PRD Review Panel

Cross-functional review of a product requirements document, before the review meeting.

[![Open the live app](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://prd-review-panel.streamlit.app)

**Live demo:** [prd-review-panel.streamlit.app](https://prd-review-panel.streamlit.app). No sign-in or API key needed.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![shadcn/ui](https://img.shields.io/badge/shadcn%2Fui-components-18181B?style=flat-square&logo=shadcnui&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-API-8E75B2?style=flat-square&logo=googlegemini&logoColor=white)
![Tests](https://img.shields.io/badge/tests-5%20passing-2EA44F?style=flat-square)

![PRD Review Panel](docs/screenshot.png)

## Overview

PRD Review Panel assesses a product spec from five functional perspectives: engineering, design,
data science, finance, and legal & trust. Each reviewer returns a score, a one-sentence assessment,
its most important concern and the question it would raise in the review. The tool combines these
into a readiness score, a section-coverage check and three recommended actions.

## Problem

Most PRD feedback is predictable: undefined success metrics, unbounded scope, unquantified cost,
missing risk assessment. It usually surfaces late, in the review meeting, after estimates and design
work have already started. Surfacing it while the document is still a draft shortens the review cycle.

## How it works

```mermaid
flowchart LR
    PRD[PRD text] --> C[Section coverage<br/>rule-based]
    PRD --> K{API key}
    K -->|available| G[Gemini<br/>five reviewer assessments<br/>structured JSON]
    K -->|not available| O[Offline review<br/>derived from coverage]
    G --> R[Readiness score<br/>recommended actions]
    O --> R
    C --> R
    R --> E[Markdown export]
```

| Component | File |
|---|---|
| Reviewer definitions, prompt, scoring, coverage check, export | `review.py` |
| Gemini client (JSON output, retry on rate limits) | `llm.py` |
| Interface | `app.py`, `ui.py` |

## Design decisions

| Decision | Rationale |
|---|---|
| Separate functional reviewers rather than a single reviewer | A single reviewer averages perspectives. Separate reviewers expose the trade-offs a real review has to resolve, such as design scope versus cost. |
| Each reviewer states the question it will ask | A score is easy to ignore; a specific question can be answered in the document before the meeting. |
| Configurable review style (Supportive, Direct, Critical) | The same gaps, calibrated to the audience: an early draft or an approval-ready spec. |
| Section coverage is rule-based | Detecting a missing metrics section does not need a model. It is instant, free and deterministic. |
| Offline mode | The tool works without an API key, so anyone can evaluate it immediately. |

## Success metrics

| Metric | Definition |
|---|---|
| Activation | Share of sessions that review a user-provided document rather than the sample |
| Iteration rate | Share of reviews followed by an edit and a second review with a higher score |
| Quality guardrail | Reviews flagged as inaccurate, per 100 reviews |

## Getting started

```bash
pip install -r requirements.txt
streamlit run app.py
```

Without a key the app runs a rule-based review. To enable model-based reviews, set
`GEMINI_API_KEY` (see below). The model can be changed with the `GEMINI_MODEL` environment variable
(default `gemini-3.5-flash-lite`).

Run the tests (offline, no key required):

```bash
python -m unittest discover tests
```

## Deploy on Streamlit Community Cloud

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub and choose **Create app**.
2. Pick this repository, branch `main` and main file `app.py`.
3. Open **Advanced settings > Secrets** and paste your key (the format is in
   `.streamlit/secrets.toml.example`):

   ```toml
   GEMINI_API_KEY = "your-key"
   ```

4. Deploy. Visitors never see or enter the key; the sidebar shows **AI mode** when it is set
   and **Demo mode** when it is not. To change the key later, edit it under the app's
   **Settings > Secrets**.

Locally, put the same line in `.streamlit/secrets.toml` or a `.env` file; both are excluded from Git.

## Roadmap

- Import from `.docx` and Google Docs
- Configurable reviewer panels (for example Sales or Customer Support)
- Version comparison: review two drafts and report what improved
