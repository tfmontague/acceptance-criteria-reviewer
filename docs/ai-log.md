# How I used AI

> Independent portfolio project built with synthetic data. Not affiliated with or endorsed by any employer or client.

- **Discover & Define:** positioning decided before any code: the AI reviews, the human writes and decides. Every screen says so.
- **Develop:** Claude drafted the rubric, the tool schema and the five invented story sets; I chose which flaws to plant. Lesson from Project 2 applied: the two held-out sets were written before the first prompt ran.
- **Measure:** rule-based scoring instead of a judge model, so each evaluation costs only the reviewer calls. v1 found 21/22 planted flaws but raised 6 medium/high false alarms on 3 clean stories.
- **Iterate:** v2 added severity definitions and a rule against nitpicking well-covered stories: false alarms 6 → 1 (original sets) and 7 → 3 (held-out), for one more missed flaw in each.
- **Override:** spot-checking v2's held-out false alarms showed one (K-2: no criterion for accepting the offer) is a real gap I missed in the answer key. I left the key unchanged so versions stay comparable, and recorded it.
