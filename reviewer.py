"""Acceptance Criteria Reviewer: rubric, prompts and the model call.

The author writes the user stories and acceptance criteria. The reviewer only
checks them against a quality rubric and suggests fixes; the author accepts or
rejects each one. The model returns its review through a tool call, so the
output is always structured.
"""
from __future__ import annotations

import json

LIVE_MODEL = "claude-haiku-5-5"
MAX_INPUT_CHARS = 4000
MAX_TOKENS = {"v1": 4000, "v2": 4000}

CATEGORIES = {
    "ambiguous_term": "Ambiguous word or phrase",
    "untestable": "Not testable",
    "missing_edge_case": "Missing edge case",
    "not_gwt": "Not in Given/When/Then form",
    "invest": "INVEST problem (story too big, not independent, no clear value)",
}
SEVERITY_POINTS = {"high": 25, "medium": 12, "low": 5}

PROMPTS = {
    "v1": """You review user stories and acceptance criteria written by a product team.
You do not write stories. You check the author's work against a quality rubric
and suggest specific fixes the author can accept or reject.

Rubric:
- ambiguous_term: words a tester can't verify, such as "fast", "easy",
  "appropriate", "user-friendly", "timely".
- untestable: a criterion with no observable pass/fail outcome.
- missing_edge_case: an important error, empty, boundary or permission case the
  criteria don't cover.
- not_gwt: criteria not written as Given/When/Then.
- invest: the story is too big to deliver in one sprint, depends on another
  story, or has no clear user value.

For each story, call out every real problem. For each finding give the category,
a severity (high, medium or low), the exact phrase at fault copied from the text
(empty for story-level problems), the issue in one sentence, and a suggested
rewrite. A story with no problems gets no findings. Call submit_review once.""",
    # v2: v1 flagged 6 medium-severity "missing edge cases" on 3 well-written stories (evaluation)
    "v2": """You review user stories and acceptance criteria written by a product team.
You do not write stories. You check the author's work against a quality rubric
and suggest specific fixes the author can accept or reject. Authors stop reading
a reviewer that nitpicks, so every finding must be worth their time.

Rubric:
- ambiguous_term: words a tester can't verify, such as "fast", "easy",
  "appropriate", "user-friendly", "timely".
- untestable: a criterion with no observable pass/fail outcome.
- missing_edge_case: an error, empty, boundary or permission case that is missing
  AND would change what gets built or cause a defect if nobody decided it.
- not_gwt: criteria not written as Given/When/Then. Flag once per story.
- invest: the story is too big to deliver in one sprint, depends on another
  story, or has no clear user value.

Severity:
- high: a developer or tester could not build or test the story as written.
- medium: likely to cause rework or a defect.
- low: a nice-to-have improvement.

Before you flag a missing edge case, check whether the criteria already cover the
main error and boundary cases. If they do, the story is well written: give at
most one low-severity edge case, or none. Never flag an edge case only because
input formatting (case, whitespace) or an unlikely scenario is not spelled out.

For each finding give the category, severity, the exact phrase at fault copied
from the text (empty for story-level problems), the issue in one sentence, and a
suggested rewrite. A story with no real problems gets no findings.
Call submit_review once.""",
}

TOOL = {
    "name": "submit_review",
    "description": "Return the review of every story in the input.",
    "input_schema": {
        "type": "object",
        "properties": {
            "stories": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "story_id": {"type": "string", "description": "The id or title as written in the input"},
                        "title": {"type": "string"},
                        "findings": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "category": {"type": "string", "enum": list(CATEGORIES)},
                                    "severity": {"type": "string", "enum": ["high", "medium", "low"]},
                                    "phrase": {"type": "string", "description": "Exact text at fault, copied from the input; empty for story-level problems"},
                                    "issue": {"type": "string"},
                                    "suggested_rewrite": {"type": "string"},
                                },
                                "required": ["category", "severity", "phrase", "issue", "suggested_rewrite"],
                            },
                        },
                    },
                    "required": ["story_id", "title", "findings"],
                },
            }
        },
        "required": ["stories"],
    },
}


def format_set(stories: list[dict]) -> str:
    """Render stories the way an author would paste them."""
    parts = []
    for s in stories:
        crit = "\n".join(f"- {c}" for c in s["criteria"])
        parts.append(f"{s['id']}: {s['title']}\n{s['story']}\nAcceptance criteria:\n{crit}")
    return "\n\n".join(parts)


def story_score(findings: list[dict]) -> int:
    return max(0, 100 - sum(SEVERITY_POINTS.get(f.get("severity"), 0) for f in findings))


def set_score(review: dict, accepted: set | None = None) -> int:
    """Average story score. `accepted` holds (story_id, finding_index) pairs whose fix was accepted."""
    accepted = accepted or set()
    scores = []
    for s in review.get("stories", []):
        open_f = [f for i, f in enumerate(s.get("findings", [])) if (s["story_id"], i) not in accepted]
        scores.append(story_score(open_f))
    return round(sum(scores) / len(scores)) if scores else 100


def review(client, text: str, version: str = "v1", model: str = LIVE_MODEL, attempts: int = 3) -> dict:
    """One call; retried if the tool output comes back malformed (seen in repeat runs, Dec 9)."""
    text = text[:MAX_INPUT_CHARS]
    for attempt in range(attempts):
        resp = client.messages.create(
            model=model,
            max_tokens=MAX_TOKENS[version],
            system=PROMPTS[version],
            tools=[TOOL],
            tool_choice={"type": "tool", "name": "submit_review"},
            messages=[{"role": "user", "content": f"Review these stories:\n\n{text}"}],
        )
        out = next(b for b in resp.content if b.type == "tool_use").input
        try:
            if isinstance(out.get("stories"), str):  # occasionally returned as a JSON string
                out["stories"] = json.loads(out["stories"])
            if not isinstance(out.get("stories"), list) or not all(
                    isinstance(x, dict) and "story_id" in x and isinstance(x.get("findings"), list) for x in out["stories"]):
                raise ValueError("stories missing or malformed")
        except (ValueError, json.JSONDecodeError):
            if attempt == attempts - 1:
                raise
            continue
        out["_usage"] = {"input_tokens": resp.usage.input_tokens, "output_tokens": resp.usage.output_tokens,
                         "stop_reason": resp.stop_reason, "attempts": attempt + 1}
        return out
