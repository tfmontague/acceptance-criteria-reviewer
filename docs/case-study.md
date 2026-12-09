# Acceptance Criteria Reviewer

**You write the stories; it finds what a tester couldn't test, and you decide what to change.**

| | |
| --- | --- |
| **Role** | Product manager (solo build with AI assistance) |
| **Timeline** | December 2026, about half a day |
| **AI technique** | LLM evaluation against a quality rubric, with human decisions |
| **Tools** | Claude Haiku 5.5 (reviewer), Python, Streamlit |
| **Links** | [Try it](https://portfolio.lean6.org/projects/acceptance-criteria-reviewer-demo.html) · [Live app](https://acceptance-criteria-reviewer.streamlit.app/) · [PRD](prd.md) · [Code](https://github.com/tfmontague/acceptance-criteria-reviewer) · [Full case study](https://github.com/tfmontague/acceptance-criteria-reviewer/blob/main/docs/case-study.md) |

> Independent portfolio project built with synthetic data. Not affiliated with or endorsed by any employer or client.

## Summary

- **Problem:** criteria like "the dashboard loads fast" pass refinement because everyone reads their own meaning into them, and engineers find the gap mid-sprint.
- **Solution:** a reviewer, not a generator. It checks human-written stories against a five-part rubric, quotes the phrase at fault and suggests a rewrite; the author accepts or rejects each one.
- **Result (evaluation on invented story sets, 3 runs each):** v1 caught nearly every planted flaw but averaged about 6 false alarms on well-written stories. v2 cut false alarms by about two thirds (held-out: 6.7 → 3.3 per run) for about one more missed flaw.

## Roadmap highlights

The project began in **Discover & Define**, with a familiar problem: vague criteria like "loads fast" pass refinement and only surface mid-sprint. Authors want their stories checked, not written for them.

In the **Decide** phase, a reviewer with human decisions beat a word list, which misses context, and a story generator, which removes the author's thinking.

During **Develop**, I built a five-part rubric that returns each finding with the exact phrase, a severity and a suggested rewrite, so the author can accept or reject each one and watch the score update.

For **Launch**, the plan is a four-sprint pilot on two scrum teams, gated on an accept rate above 50% and fewer mid-sprint clarifications.

When it came to **Measure**, v2 averaged 1.7 false alarms on well-written stories over three runs, against 5.7 for v1, while still catching most planted flaws (evaluation).

Finally, in **Iterate**, v1's nitpicking proved to be the real product risk, so v2 defined severity by consequence. Repeat runs showed the gain was real but smaller than the first run suggested.

## Discover & Define

### Problem and opportunity

Acceptance criteria are where a product team's intent becomes something a tester can check. When a criterion says "handles opt-outs appropriately", the engineer decides what "appropriately" means, usually mid-sprint and often differently from the product manager. Today the check is a careful reviewer in refinement, and how careful depends on the meeting.

A word list would catch "fast" and "easy". It would miss "The payment should be correct", which contains no banned word but is still untestable, and it can't tell that an expense rejection with no reason is a missing edge case. That context is what the model adds.

### Discovery

**Method:** simulated, drawn from my experience delivering software projects. I wrote three personas and five invented story sets for generic products (clinic appointment reminders, expense approval, library holds, pharmacy refills, parking permits).

**Personas:** Priya, a product manager who can't see her own ambiguity; Marcus, a QA lead who finds untestable criteria at test time; Lena, an engineering lead tired of edge cases decided ad hoc.

**Insights:**
1. The flaws cluster in five patterns: vague words, no pass/fail outcome, missing edge cases, no Given/When/Then structure, oversized stories. These became the rubric.
2. Authors resist tools that write for them, because the story is their thinking. This set the positioning.
3. A reviewer that nitpicks gets ignored. This one came from the v1 evaluation (see Iterate), and it became the main design constraint.

**What changed the first idea:** the first version of this idea was an AI that drafts stories from a feature brief. I dropped it: it removes the thinking a product manager is accountable for, and generated criteria tend to be generic. Reviewing keeps the author in charge and still saves the time.

### Goals and success criteria

**Problem statement:** story authors need a fast, low-noise check that their acceptance criteria are testable before refinement.

| Goal | Measure |
| --- | --- |
| Catch what a careful reviewer would | Planted-flaw recall ≥ 85% on held-out sets |
| Don't waste the author's time | ≤ 1 high/medium false alarm per clean story |
| Keep the author in control | 100% of changes accepted by the author; accept rate above 50% in a pilot |

**Out of scope:** writing stories, estimating, backlog tool integration.

## Decide

### Options and decision

| Option | Value | Effort | Risk | Decision |
| --- | --- | --- | --- | --- |
| Checklist and word list (no AI) | Medium | Low | Misses context | Rejected; the words became rubric examples |
| AI writes the stories | High apparent speed | Medium | Generic output; unclear ownership | Rejected |
| **AI reviewer with human decisions** | High | Medium | Noise erodes trust | **Chosen** |

The deciding reason: the author stays accountable for the story, and the tool's job is to make their own work testable.

### Requirements

1. Every finding names one rubric category and shows the exact phrase at fault, the issue and a suggested rewrite.
2. Given a finding, it starts Undecided, and the revised set includes its rewrite only if the author chose Accept.
3. The score is 100 per story minus 25/12/5 per open high/medium/low finding, so accepting a fix moves it immediately.

**AI quality bar:** ≥ 85% recall and ≤ 1 high/medium false alarm per clean story, on held-out sets. Full requirements in the [PRD](prd.md).

## Develop

### Design

Flow: paste stories → Review → findings by story → Accept or Reject each → score updates → download revised stories (Markdown) and the review log (CSV).

![Review of the clinic reminder set: score before and after, and the first finding](images/review-overview.png)
*Each finding quotes the phrase at fault and suggests a testable rewrite. The projected score only moves when the author accepts.*

![Accept and reject decisions on two stories](images/review-decisions.png)
*A well-covered story (R-2) gets a single low-severity suggestion; a vague one (R-3) gets five findings. The author decides on each.*

**AI experience choices:**
- Severity is defined by consequence: high means a tester couldn't test it as written.
- Story-level fixes (split this story) are listed as to-dos rather than applied, because only the author can split a story.
- A clean story says so plainly: "No problems found."

### Build

```mermaid
flowchart LR
  A[Author's stories] --> B[Reviewer: Haiku, forced tool call]
  B --> C[Findings: category, severity, phrase, rewrite]
  C --> D[Author accepts or rejects]
  D --> E[Revised stories + review log]
  F[Invented sets + answer key] --> G[evaluate.py: rule-based scoring]
  C --> G
```

- **Synthetic data:** 18 invented stories with 32 planted flaws and 5 clean stories. The two held-out sets were written before the first prompt ran. Project 2 taught me that writing them after tuning hides overfitting.
- **Scoring without a judge model:** a planted vague or untestable phrase counts as found when a finding quotes at least half its words; story-level flaws count when the category matches. This makes evaluation repeatable and cheap: about $0.04 per full run (estimate).

| First run (evaluation results) | Planted flaws found | False alarms on clean stories |
| --- | --- | --- |
| v1, original 3 sets | 21 of 22 | 6 (3 stories) |
| v2, original 3 sets | 20 of 22 | 1 (3 stories) |
| v1, 2 held-out sets | 10 of 10 | 7 (2 stories) |
| v2, 2 held-out sets | 9 of 10 | 3 (2 stories) |


**Repeat runs (3 each, from the Responsible AI Evaluation Kit).** The first-run numbers above turned out to be at the lucky end for v2, so these are the numbers to quote:

| Prompt (3 runs each) | Planted flaws found | False alarms on clean stories |
| --- | --- | --- |
| v1, original 3 sets | 19 to 20 of 22 | 4 to 7 (average 5.7) |
| v2, original 3 sets | 17 to 21 of 22 | 1 to 3 (average 1.7) |
| v1, 2 held-out sets | 10 of 10 every run | 5 to 9 (average 6.7) |
| v2, 2 held-out sets | 9 to 10 of 10 | 3 to 4 (average 3.3) |

v2 cuts false alarms by about two thirds in every comparison, at a cost of about one missed flaw per run.

## Launch

**Pilot:** authors on two scrum teams use it before refinement for four sprints. Gate to widen: accept rate above 50% and no rise in mid-sprint clarifications.

**Customer pitch:** "Find out what your tester can't test before the sprint starts." **Main objection:** "Will it rewrite my stories?" No: it suggests, and nothing changes until you accept.

**Enablement:** a 15-minute demo using the deliberately flawed sets, focused on rejecting suggestions as well as accepting them.

## Measure

| Type | Metric | Target |
| --- | --- | --- |
| North star | Stories sent back for clarification mid-sprint | Down 40% in pilot |
| Adoption | Share of refined stories reviewed first | 60% |
| AI quality | Held-out recall / false alarms per clean story | ≥ 85% / ≤ 1 (v2: 93% average, 1.7 per clean story; evaluation, 3 runs) |
| Guardrail | Share of suggestions accepted | Above 50% |

**Experiment:** two pilot teams compared with two teams working as today, over four sprints. No real-world results yet; all numbers are evaluations on invented stories.

## Responsible AI

1. **Noise** wastes authors' time and teaches them to ignore findings. It is tracked as false alarms each release, plus the accept rate.
2. **Over-reliance:** "the AI passed it" is not a sign-off. A clean review is labeled as a check, and refinement still happens.
3. **Changed intent:** a rewrite can change what the author meant. Nothing is applied without Accept, and the CSV keeps every decision.

Model card: see the Responsible AI Evaluation Kit.

## Iterate

| Version | What changed | Why (evidence) | Result |
| --- | --- | --- | --- |
| v1 | Rubric prompt | Baseline | 21 of 22 found; 6 false alarms on clean stories ("lowercase replies aren't covered") |
| v2 | Severity defined by consequence; flag an edge case only if it changes what gets built; at most one low finding on a well-covered story | v1's noise | First run: 20 of 22, 1 false alarm. Over 3 runs: false alarms 5.7 → 1.7 (original), 6.7 → 3.3 (held-out) |

**Human spot check:** of v2's 3 held-out false alarms, one (no criterion for accepting a parking-space offer) is a real gap I missed when writing the answer key. I kept the key unchanged so the versions stay comparable.

**Next cycle:** v2 is still above the false-alarm target on held-out sets (1.7 per clean story vs. ≤ 1, averaged over 3 runs). Next I'll test a two-pass review that drops findings below a confidence threshold, and check that accepted rewrites actually pass a second review.

## Retrospective

**What worked:** writing held-out sets first, and scoring with rules instead of a judge, which made each iteration take minutes.

**What I'd change:** run each version several times from the start. My first single run made v2 look better than it is (1 false alarm; the 3-run average is 1.7), and the repeat runs also exposed an intermittent malformed-output bug that now has a retry.

**Next iterations:** a confidence threshold; re-reviewing accepted rewrites; team-specific rubric items.

## How I used AI to build this

- **Stages:** Claude drafted the rubric, schema, story sets and scoring script; I chose the flaws, the positioning and the precision rule.
- **A prompt line that changed the results:** "Before you flag a missing edge case, check whether the criteria already cover the main error and boundary cases. If they do, the story is well written." This took false alarms from about 6 to about 2 per run on the original sets.
- **Where I overrode AI:** the first idea was a story generator. I reframed it as a reviewer, which also changed the success metric from output volume to precision.
- **Time:** about 3 hours (estimate), versus an estimated 2 days without AI.
