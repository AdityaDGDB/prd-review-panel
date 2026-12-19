"""PRD Review Panel: functional reviewers assess a product requirements document."""
import re

PANEL = {
    "Engineering": "feasibility, scope, edge cases, dependencies, scalability",
    "Design": "user journey, empty and error states, accessibility, interaction cost",
    "Data Science": "success metrics, baselines, guardrail metrics, experiment design",
    "Finance": "build and running cost (including model inference), revenue impact, opportunity cost",
    "Legal & Trust": "privacy, consent, AI safety and failure modes, compliance",
}

TONES = {
    "Supportive": "Be constructive and encouraging, as a mentor would be.",
    "Direct": "Be direct and specific, as a senior colleague would be.",
    "Critical": "Be rigorous and demanding, as an executive approval board would be. Do not soften gaps.",
}

# Section -> phrases that indicate it is covered. Drives the checklist and the offline review.
SECTIONS = {
    "Problem": ["problem", "pain", "why now", "opportunity"],
    "Users": ["user", "persona", "customer", "audience", "segment"],
    "Success metrics": ["metric", "kpi", "measure", "success", "target", "baseline", "%"],
    "Scope & non-goals": ["non-goal", "out of scope", "not in scope", "won't", "will not"],
    "Risks": ["risk", "mitigat", "concern", "failure", "hallucinat", "privacy"],
    "Rollout": ["rollout", "launch", "a/b", "experiment", "beta", "phase", "milestone"],
}

# Sections each reviewer weighs most heavily in the offline review.
FOCUS = {
    "Engineering": ["Scope & non-goals", "Rollout"],
    "Design": ["Users", "Problem"],
    "Data Science": ["Success metrics", "Rollout"],
    "Finance": ["Success metrics", "Problem"],
    "Legal & Trust": ["Risks"],
}

OFFLINE_SUMMARY = {
    "Engineering": ("Scope is not bounded. Without non-goals and a rollout plan, estimates will be unreliable.",
                    "Scope is bounded clearly enough to estimate."),
    "Design": ("The target user and their current problem are not described clearly enough to design for.",
               "User and problem are clear. Next, specify empty and error states."),
    "Data Science": ("Success is not defined. Add a primary metric, a baseline and guardrail metrics.",
                     "Metrics and the measurement approach are defined."),
    "Finance": ("Business impact and running cost are not quantified.",
                "The business case is stated."),
    "Legal & Trust": ("There is no risk assessment. AI features need privacy, safety and failure-mode coverage.",
                      "Risks are identified with mitigations."),
}

SYSTEM = """You chair a PRD review. Each reviewer assesses the document only from their own function.
Reviewers (name: focus):
{panel}

Tone: {tone}

Return JSON exactly in this shape:
{{"summary": "one-sentence overall assessment",
  "panel": [{{"reviewer": "<reviewer name>", "score": 1-5, "assessment": "one sentence",
             "concern": "the most important gap from this function's perspective",
             "question": "the question this reviewer will raise in the review meeting"}}],
  "actions": ["action 1", "action 2", "action 3"]}}
Include every reviewer once, in the order given. Refer to the PRD's actual content; never invent facts about it."""


def checklist(prd: str) -> dict[str, bool]:
    text = prd.lower()
    return {name: any(word in text for word in words) for name, words in SECTIONS.items()}


def readiness(result: dict) -> int:
    """Average reviewer score mapped to 0-100."""
    scores = [p["score"] for p in result["panel"]]
    return round((sum(scores) / len(scores) - 1) / 4 * 100) if scores else 0


def offline_review(prd: str) -> dict:
    """Rule-based review from the section checklist. No API key needed."""
    found = checklist(prd)
    panel = []
    for reviewer, focus in FOCUS.items():
        missing = [s for s in focus if not found[s]]
        score = 1 + round(4 * (len(focus) - len(missing)) / len(focus))
        gap, ok = OFFLINE_SUMMARY[reviewer]
        panel.append({
            "reviewer": reviewer,
            "score": score,
            "assessment": ok if not missing else gap,
            "concern": f"Missing: {', '.join(missing)}." if missing else "No blocking concerns.",
            "question": f"How does this PRD address {missing[0].lower()}?" if missing else "What is the smallest version we can test first?",
        })
    gaps = [s for s, ok in found.items() if not ok]
    words = len(re.findall(r"\w+", prd))
    return {
        "summary": f"{words}-word PRD covering {len(found) - len(gaps)} of {len(found)} core sections.",
        "panel": panel,
        "actions": [f"Add a '{s}' section." for s in gaps[:3]] or ["Remove anything not needed for the first decision."],
    }


def ai_review(prd: str, key: str, tone: str = "Direct") -> dict:
    from llm import ask_json

    panel = "\n".join(f"- {name}: {focus}" for name, focus in PANEL.items())
    result = ask_json(SYSTEM.format(panel=panel, tone=TONES[tone]), f"PRD:\n\n{prd}", key, temperature=0.5)
    for p in result["panel"]:
        p["score"] = max(1, min(5, int(p["score"])))
    return result


def to_markdown(result: dict, found: dict[str, bool]) -> str:
    lines = [f"# PRD review: readiness {readiness(result)}/100", "", result["summary"], "", "## Reviewers"]
    for p in result["panel"]:
        lines += [f"### {p['reviewer']} ({p['score']}/5)", p["assessment"], "",
                  f"- **Concern:** {p['concern']}", f"- **Question for the review:** {p['question']}", ""]
    lines += ["## Recommended actions"] + [f"{i}. {a}" for i, a in enumerate(result["actions"], 1)]
    lines += ["", "## Section coverage"] + [f"- [{'x' if ok else ' '}] {s}" for s, ok in found.items()]
    return "\n".join(lines)
