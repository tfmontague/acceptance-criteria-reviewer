# Acceptance Criteria Reviewer

A reviewer, not a generator: you write the user stories and acceptance criteria, it checks them against a quality rubric and suggests a fix for each problem, and you accept or reject every suggestion.

> Independent portfolio project built with synthetic data. Not affiliated with or endorsed by any employer or client.

| | |
| --- | --- |
| **AI technique** | LLM evaluation against a quality rubric, with human decisions |
| **Demo** | [Live app](https://portfolio.lean6.org/app/acceptance-criteria-reviewer/) on the portfolio (saved results, never sleeps) · [Streamlit app](https://acceptance-criteria-reviewer.streamlit.app/) to review your own stories (capped live mode) |
| **Case study** | [docs/case-study.md](docs/case-study.md) |
| **PRD** | [docs/prd.md](docs/prd.md) |

## Rubric

| Check | Example it catches |
| --- | --- |
| Ambiguous word or phrase | "loads fast", "in a timely manner", "appropriately" |
| Not testable | "The queue is fair." |
| Missing edge case | Rejection with no reason; approval after the payroll cutoff |
| Not in Given/When/Then form | A list of statements with no precondition or trigger |
| INVEST problem | One story covering five features |

Each finding has a severity, the exact phrase at fault and a suggested rewrite. The quality score is 100 per story minus 25, 12 or 5 points per open high, medium or low finding.

## How it works

- `reviewer.py`: rubric, prompts (v1, v2) and the `submit_review` tool schema.
- `data/make_story_sets.py`: writes five invented story sets (18 stories, 32 planted flaws, 5 clean stories). Two sets are held out and were written before any prompt tuning.
- `evaluate.py`: rule-based scoring against the answer key (no judge model): planted flaws found, and false alarms on clean stories.
- `app.py`: Streamlit app. Demo mode uses saved reviews (no API calls); live mode allows 5 reviews per session.

## Results (evaluation on invented story sets)

| First run | Planted flaws found | False alarms on clean stories |
| --- | --- | --- |
| v1, original 3 sets | 21 of 22 | 6 (3 stories) |
| v2, original 3 sets | 20 of 22 | 1 (3 stories) |
| v1, 2 held-out sets | 10 of 10 | 7 (2 stories) |
| v2, 2 held-out sets | 9 of 10 | 3 (2 stories) |

A false alarm is a high- or medium-severity finding on a story with no planted flaws. First run per version above; repeat runs below (3 each, from the [Responsible AI Evaluation Kit](https://github.com/tfmontague/responsible-ai-kit)):

| Prompt (3 runs each) | Planted flaws found | False alarms on clean stories |
| --- | --- | --- |
| v1, original 3 sets | 19 to 20 of 22 | 4 to 7 (average 5.7) |
| v2, original 3 sets | 17 to 21 of 22 | 1 to 3 (average 1.7) |
| v1, 2 held-out sets | 10 of 10 every run | 5 to 9 (average 6.7) |
| v2, 2 held-out sets | 9 to 10 of 10 | 3 to 4 (average 3.3) |

v2 cuts false alarms by about two thirds in every comparison, at a cost of about one missed flaw per run.

## Run it

```bash
pip install -r requirements.txt
# put ANTHROPIC_API_KEY = "..." in .streamlit/secrets.toml (git-ignored)
python data/make_story_sets.py
python evaluate.py v2            # or: python evaluate.py v2 holdout
streamlit run app.py
```
