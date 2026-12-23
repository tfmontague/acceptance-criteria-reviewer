"""Acceptance Criteria Reviewer: Streamlit demo.

You write the stories; the reviewer checks them against a rubric and suggests
fixes; you accept or reject each one. Demo mode uses saved reviews (no API
calls). Live mode is capped per session.
Run locally:  streamlit run app.py
"""
import csv
import io
import json
from pathlib import Path

import streamlit as st

from reviewer import CATEGORIES, MAX_INPUT_CHARS, format_set, review, set_score, story_score

DISCLAIMER = ("Independent portfolio project built with synthetic data. "
              "Not affiliated with or endorsed by any employer or client.")
LIVE_CAP = 5
HERE = Path(__file__).parent
SEV_ICON = {"high": "🔴", "medium": "🟠", "low": "🟢"}

from site_header import site_header  # noqa: E402

st.set_page_config(page_title="Acceptance Criteria Reviewer", page_icon=str(Path(__file__).parent / "static" / "favicon.png"), layout="wide")


@st.cache_data
def load_demo():
    sets = {s["id"]: s for s in json.loads((HERE / "data/story_sets.json").read_text())["sets"] if not s["heldout"]}
    ev = json.loads((HERE / "data/eval_v2.json").read_text())
    out = []
    for run, s in zip(ev["runs"], sets.values()):
        r = dict(run["review"]); r.pop("_usage", None)
        out.append({"name": s["name"], "context": s["context"], "stories": s["stories"], "review": r})
    return out


def revise(stories, rv, decisions):
    """Apply accepted rewrites. Returns revised stories and story-level notes."""
    by_id = {s["id"]: {**s, "criteria": list(s["criteria"]), "notes": []} for s in stories}
    for srev in rv["stories"]:
        sid = srev["story_id"].split(":")[0].strip()
        s = by_id.get(sid)
        if not s:
            continue
        for i, f in enumerate(srev["findings"]):
            if decisions.get((srev["story_id"], i)) != "Accept":
                continue
            rw = f["suggested_rewrite"].removeprefix("Add: ").strip()
            phrase = (f.get("phrase") or "").strip().rstrip(".")
            idx = next((k for k, c in enumerate(s["criteria"]) if phrase and phrase.lower() in c.lower()), None)
            if f["category"] in ("ambiguous_term", "untestable") and idx is not None:
                s["criteria"][idx] = rw
            elif f["category"] == "missing_edge_case":
                s["criteria"].append(rw)
            else:
                s["notes"].append(f"{CATEGORIES[f['category']]}: {rw}")
    return list(by_id.values())


def to_markdown(name, revised):
    lines = [f"# {name}: revised stories", "", f"> {DISCLAIMER}", ""]
    for s in revised:
        lines += [f"## {s['id']}: {s['title']}", "", s["story"], "", "**Acceptance criteria**", ""]
        lines += [f"- {c}" for c in s["criteria"]]
        if s["notes"]:
            lines += ["", "**Still to do**", ""] + [f"- {n}" for n in s["notes"]]
        lines.append("")
    return "\n".join(lines)


def to_csv(rv, decisions):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["story", "category", "severity", "phrase", "issue", "suggested_rewrite", "decision"])
    for srev in rv["stories"]:
        for i, f in enumerate(srev["findings"]):
            w.writerow([srev["story_id"], CATEGORIES[f["category"]], f["severity"], f.get("phrase", ""),
                        f["issue"], f["suggested_rewrite"], decisions.get((srev["story_id"], i), "Undecided")])
    return buf.getvalue()


def revise_text(text, rv, decisions):
    """Live mode: apply accepted rewrites to the pasted text; list the rest as notes."""
    notes = []
    for srev in rv["stories"]:
        for i, f in enumerate(srev["findings"]):
            if decisions.get((srev["story_id"], i)) != "Accept":
                continue
            phrase = (f.get("phrase") or "").strip()
            if f["category"] in ("ambiguous_term", "untestable") and phrase and phrase in text:
                text = text.replace(phrase, f["suggested_rewrite"], 1)
            else:
                notes.append(f"- {srev['story_id']} ({CATEGORIES[f['category']]}): {f['suggested_rewrite']}")
    md = f"# Revised stories\n\n> {DISCLAIMER}\n\n{text}\n"
    return md + ("\n## Accepted additions and changes\n\n" + "\n".join(notes) + "\n" if notes else "")


def show_review(name, stories, rv, key, raw_text=None):
    decisions = {}
    st.markdown("Accept or reject each suggestion. Nothing changes in your stories until you accept it.")
    score_slot = st.empty()
    texts = {s["id"]: s for s in stories}
    for srev in rv["stories"]:
        sid = srev["story_id"].split(":")[0].strip()
        src = texts.get(sid)
        n = len(srev["findings"])
        with st.expander(f"**{srev['story_id']}** {srev.get('title','')} · {n} finding{'s' if n != 1 else ''} · "
                         f"score {story_score(srev['findings'])}", expanded=n > 0):
            if src:
                st.markdown(f"_{src['story']}_")
                st.markdown("\n".join(f"- {c}" for c in src["criteria"]))
            if not n:
                st.success("No problems found.")
            for i, f in enumerate(srev["findings"]):
                st.markdown(f"{SEV_ICON.get(f['severity'],'')} **{CATEGORIES[f['category']]}** · {f['severity']}"
                            + (f"  \n> {f['phrase']}" if f.get("phrase") else "")
                            + f"  \n{f['issue']}  \n**Suggested:** {f['suggested_rewrite']}")
                decisions[(srev["story_id"], i)] = st.radio(
                    "Decision", ["Undecided", "Accept", "Reject"], horizontal=True,
                    key=f"{key}-{srev['story_id']}-{i}", label_visibility="collapsed")
    accepted = {k for k, d in decisions.items() if d == "Accept"}
    rejected = sum(d == "Reject" for d in decisions.values())
    with score_slot.container():
        c1, c2, c3 = st.columns(3)
        before, after = set_score(rv), set_score(rv, accepted)
        c1.metric("Quality score: before", before)
        c2.metric("After accepted fixes (projected)", after, delta=after - before)
        c3.metric("Decisions", f"{len(accepted)} accepted · {rejected} rejected")
        st.caption("Score: 100 per story, minus 25 per high, 12 per medium and 5 per low finding still open; averaged.")
    revised = revise(stories, rv, decisions) if stories else []
    d1, d2 = st.columns(2)
    md = to_markdown(name, revised) if revised else revise_text(raw_text or "", rv, decisions)
    d1.download_button("Download revised stories (Markdown)", md, file_name="revised-stories.md")
    d2.download_button("Download review log (CSV)", to_csv(rv, decisions), file_name="review-log.csv")


# ---------- layout ----------
site_header()
st.caption(DISCLAIMER)
st.title("Acceptance Criteria Reviewer")
st.write("You write the user stories and acceptance criteria. The reviewer checks them for ambiguous words, "
         "untestable criteria, missing edge cases, Given/When/Then structure and INVEST problems, and suggests "
         "a fix for each. You decide what to accept.")

mode = st.radio("Mode", ["Demo: example story sets", "Live: review your own stories"], index=1,
                horizontal=True, label_visibility="collapsed")

if mode.startswith("Demo"):
    demo = load_demo()
    pick = st.selectbox("Example set (invented, deliberately flawed)", [d["name"] for d in demo])
    d = next(x for x in demo if x["name"] == pick)
    st.caption(d["context"] + " Saved review from prompt v2; no AI call.")
    show_review(d["name"], d["stories"], d["review"], key=d["name"])
else:
    ss = st.session_state
    ss.setdefault("calls", 0)
    try:
        key = st.secrets.get("ANTHROPIC_API_KEY")
    except Exception:
        key = None
    if not key:
        st.info("Live mode is not configured here. Try the demo mode above.")
        st.stop()
    example = format_set(load_demo()[0]["stories"][:2])
    text = st.text_area(f"Paste your stories and acceptance criteria (up to {MAX_INPUT_CHARS:,} characters)",
                        example, height=260, max_chars=MAX_INPUT_CHARS)
    st.caption("Please use invented or non-confidential stories only.")
    if st.button("Review", type="primary"):
        if ss.calls >= LIVE_CAP:
            st.warning("You've used this session's live reviews. Demo mode still has three full examples.")
        else:
            try:
                import anthropic
                with st.spinner("Reviewing..."):
                    ss.live_text = text
                    ss.live = review(anthropic.Anthropic(api_key=key), text, version="v2")
                    ss.live.pop("_usage", None)
                ss.calls += 1
            except Exception:
                st.error("The AI service didn't respond. Please try again, or use demo mode.")
    st.caption(f"Live reviews used this session: {ss.calls} of {LIVE_CAP}.")
    if ss.get("live"):
        show_review("Your stories", [], ss.live, key=f"live{ss.calls}", raw_text=ss.get("live_text"))

p = HERE / "docs/evaluation.json"
if p.exists():
    ev = json.loads(p.read_text())
    with st.expander("How well does it work? (evaluation on invented story sets)"):
        st.table([{"Run": r["run"], "Planted flaws found": f"{r['found']} of {r['planted']}",
                   "False alarms on clean stories": f"{r['false_alarms']} (on {r['clean_stories']} stories)"}
                  for r in ev["runs"]])
        st.caption("A false alarm is a high or medium finding on a story with no planted flaws. "
                   "First run per version shown. Over 3 runs each, v2 averaged 1.7 false alarms on the original sets (v1: 5.7) "
                   "and 3.3 on the held-out sets (v1: 6.7), for about one more missed flaw.")
st.divider()
st.caption(DISCLAIMER + " Built by Topaz Montague · [Portfolio](https://portfolio.lean6.org)")
