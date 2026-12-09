# PRD: Acceptance Criteria Reviewer

> Independent portfolio project built with synthetic data. Not affiliated with or endorsed by any employer or client.

## 1. Document information

| Field | Value |
| --- | --- |
| Product | Acceptance Criteria Reviewer |
| Author | Topaz Montague |
| Status | Approved for prototype |
| Version | 1.0 |
| Last updated | December 9, 2026 |
| Related | [Case study](case-study.md) · [Evaluation summary](evaluation.json) · [Code](../) |

## 2. Summary

Vague or untestable acceptance criteria get into sprints, and engineers find the gaps mid-build. The reviewer checks stories that a person has written against a five-part rubric and suggests a specific fix for each problem. The author accepts or rejects every suggestion; nothing changes without their decision. It is a reviewer, not a story generator.

## 3. Problem statement

- **Who:** product managers, business analysts and product owners who write stories; the engineers and testers who build from them.
- **Evidence (simulated discovery, drawn from the author's delivery experience):** criteria such as "loads fast" or "handles opt-outs appropriately" pass refinement because everyone reads their own meaning into them. The gap shows up as a question in the middle of a sprint, or as a defect.
- **Cost of doing nothing:** mid-sprint clarification, rework and missed scope.

## 4. Goals and non-goals

**Goals** (each tied to a metric in section 12)
- G1. Catch the problems a careful reviewer would catch before refinement.
- G2. Don't waste the author's time: well-written stories should come back clean.
- G3. Keep the author in control: every change is the author's decision.

**Non-goals**
- Writing stories or acceptance criteria from a feature idea.
- Estimating or prioritizing stories.
- Integrating with a backlog tool (a later step).

## 5. Users and personas

| Persona | Role | Goal | Pain point | Decision they make |
| --- | --- | --- | --- | --- |
| Priya | Product manager | Stories engineers can build without questions | Doesn't see her own ambiguity | Which suggestions to accept |
| Marcus | QA lead | Criteria he can turn into tests | Finds untestable criteria at test time | Whether a story is ready |
| Lena | Engineering lead | Fewer mid-sprint surprises | Edge cases decided ad hoc during the build | Whether to pull a story into the sprint |

## 6. User stories

- US-1. As Priya, I want my stories checked against a clear rubric, so that I fix problems before refinement. Priority: Must
- US-2. As Priya, I want the exact phrase at fault and a suggested rewrite, so that I can fix it in seconds. Priority: Must
- US-3. As Priya, I want to accept or reject each suggestion, so that the stories stay mine. Priority: Must
- US-4. As Marcus, I want a before/after quality score, so that I can see whether a set is ready. Priority: Should
- US-5. As Priya, I want to export the revised set and the review log, so that I can paste them into our backlog tool. Priority: Should

## 7. Decision record

| Option | Value to users | Effort | Risk | Decision |
| --- | --- | --- | --- | --- |
| A. Checklist and word list (no AI) | Medium: catches listed words | Low | Misses context: "the payment should be correct" has no banned word | Rejected; the word list became examples in the rubric |
| B. AI writes the stories | High apparent speed | Medium | Removes the thinking the author must do; generic criteria; ownership unclear | Rejected: the product's value is better human-written stories |
| C. AI reviewer with human decisions | High | Medium | False alarms erode trust | **Chosen** |

- **Criteria, in order:** the author stays accountable for the story; findings are specific enough to act on; low noise.
- **What would reopen this decision:** authors rejecting most suggestions in a pilot (noise), or teams asking for drafting help often enough to justify a separate, clearly labeled feature.

## 8. Functional requirements

| ID | Requirement | Story | Priority | Acceptance criteria |
| --- | --- | --- | --- | --- |
| FR-1 | Review against the five-part rubric | US-1 | Must | Given a set of up to 4,000 characters, when the author clicks Review, then every story is returned with zero or more findings, each in one of the five rubric categories |
| FR-2 | Pinpoint and fix | US-2 | Must | Given a finding about a phrase, then it shows the exact phrase copied from the input, a one-sentence issue, a severity and a suggested rewrite |
| FR-3 | Human decision on every finding | US-3 | Must | Given a finding, then it starts as Undecided, and the revised set includes its rewrite only if the author chose Accept |
| FR-4 | Quality score | US-4 | Should | Given a review, then the score is 100 per story minus 25/12/5 per open high/medium/low finding, averaged; accepting a finding updates the projected score immediately |
| FR-5 | Export | US-5 | Should | Given any review, when the author downloads, then they get the revised stories as Markdown and every finding with its decision as CSV |

## 9. AI requirements

| Area | Requirement |
| --- | --- |
| Approach | Claude Haiku with a forced tool call (`submit_review`) for structured findings |
| Inputs and outputs | In: pasted stories and criteria (≤ 4,000 characters). Out: per story, findings with category, severity, phrase, issue and rewrite |
| Data | No training. Evaluation uses 5 invented story sets: 18 stories, 32 planted flaws, 5 clean stories (2 sets held out, written before tuning) |
| Quality bar | Planted-flaw recall ≥ 85% and ≤ 1 high or medium false alarm per clean story, on held-out sets |
| Explainability | Every finding quotes the phrase at fault and states the issue in one sentence |
| Human in the loop | The author accepts or rejects every finding; nothing is applied automatically |
| Fallback | On API error: message and demo mode. Demo mode never calls the API |
| Speed and cost | One call per review, about 10 to 20 seconds; about $0.01 per review (estimate). Live mode capped at 5 reviews per session |
| Evaluation | `evaluate.py`, rule-based (no judge model): rerun on every prompt change, always including held-out sets |

## 10. Non-functional requirements

- **Privacy and security:** prototype stores nothing; users are asked to paste invented or non-confidential stories. API key in Streamlit secrets.
- **Accessibility:** severity shown as a word as well as a colored icon.
- **Performance:** a 4-story set reviewed in under 30 seconds.
- **Compliance awareness:** stories can contain confidential product plans; a production version needs a data agreement with the model provider and no training on customer content.

## 11. User experience

- **Flow:** paste stories → Review → findings grouped by story → Accept or Reject each → score updates → download.
- **States:** first use (prefilled example); loading (spinner); clean story ("No problems found"); error (message, demo mode offered); cap reached (prompt to use demo mode).

## 12. Success metrics

| Type | Metric | Baseline | Target |
| --- | --- | --- | --- |
| North star | Stories sent back for clarification during the sprint | Not measured today | Down 40% in pilot |
| Adoption | Share of refined stories reviewed first | 0% | 60% in pilot teams |
| AI quality | Planted-flaw recall, held-out sets | v1: 10 of 10 every run (evaluation, 3 runs) | ≥ 85%; v2: 9 to 10 of 10 |
| AI quality | High/medium false alarms on clean held-out stories | v1: 6.7 per run on 2 stories (evaluation, 3 runs) | ≤ 1 per story; v2: 3.3 per run |
| Guardrail | Share of suggestions accepted | n/a | Above 50%; lower means noise |

## 13. Experiment and rollout plan

- **Hypothesis:** if authors review stories before refinement, mid-sprint clarifications fall by 40% without longer refinement meetings.
- **Design:** two scrum teams use it for four sprints; two teams don't. Compare clarification requests and story rework.
- **Rollout:** author self-use → team pilot → backlog tool integration.

## 14. Risks and responsible AI

| Risk | Who could be harmed | Likelihood | Impact | Mitigation | Owner |
| --- | --- | --- | --- | --- | --- |
| Noise: too many false alarms | Authors' time, trust in the tool | Happened in v1 | High | v2 precision rules; false alarms tracked each release; acceptance rate guardrail | Product manager |
| Over-reliance: "the AI passed it" | Team, users of the product | Medium | Medium | A clean review is labeled as a check, not a sign-off; refinement still happens | Product manager |
| Rewrites change intent | Users of the product | Medium | Medium | Nothing applied without the author accepting; review log exported | Product manager |
| Confidential plans sent to a third party | Company | Medium | High | Prototype: invented stories only; production: data agreement | Security lead |

## 15. Dependencies and assumptions

- A low-cost model that reliably follows a rubric and tool schema.
- Teams willing to add a review step before refinement.
- The invented story sets resemble real backlog quality closely enough for early testing.

## 16. Open questions

- [ ] Should the score be shown to anyone other than the author?
- [ ] Should teams be able to add their own rubric items (for example, an accessibility criterion)?
- [ ] Is a 5-review session cap right for a public demo?

## 17. Milestones

| Milestone | Exit criteria | Target date |
| --- | --- | --- |
| Prototype and evaluation | v2 evaluated on original and held-out sets | Dec 9, 2026 |
| Demo live | Streamlit app and site demo published | Dec 9, 2026 |

## 18. Iteration plan and log

- **Cadence:** rerun the evaluation on every prompt or model change; add a new held-out set each cycle.
- **What gets revisited:** the precision rules, if accepted-suggestion rates fall in a pilot.

| Version | Date | Change | Evidence | Result |
| --- | --- | --- | --- | --- |
| v1 | Dec 9, 2026 | First rubric prompt | 21 of 22 planted flaws, but 6 high/medium false alarms on 3 clean stories | High recall, too noisy |
| v2 | Dec 9, 2026 | Severity definitions; flag missing edge cases only if they change what gets built; at most one low finding on a well-covered story | First run: 20 of 22, 1 false alarm. 3 runs: false alarms 5.7 → 1.7 (original), 6.7 → 3.3 (held-out); recall about 1 flaw lower | Adopted. Noise down, held-out still above target |

All results are evaluations on invented story sets. Repeat runs (3 each) are in the Responsible AI Evaluation Kit; they replaced the single-run numbers in the summary metrics.

## 19. Appendix

- Prompts: `reviewer.py` (`PROMPTS["v1"]`, `["v2"]`)
- Story sets and answer key: `data/make_story_sets.py`, `data/story_sets.json`
- Raw reviews and scoring: `data/eval_*.json`
- Model: `claude-haiku-5-5`, forced tool choice, `max_tokens` 4,000
