"""Run the reviewer on the invented story sets and score it against the answer key.

Scoring is rule-based (no judge model), so it is cheap and repeatable:
- A planted ambiguous/untestable flaw is found when a finding on the same story
  is ambiguous_term or untestable AND its phrase overlaps the planted phrase
  (at least half of the planted words).
- A planted missing_edge_case, not_gwt or invest flaw is found when the same
  story has an unused finding of that category.
- False alarms: high or medium findings on clean stories (no planted flaws).

Usage: python evaluate.py v1            (original 3 sets)
       python evaluate.py v1 holdout    (held-out 2 sets)
"""
import json
import re
import sys
from pathlib import Path

import anthropic

from keys import api_key
from reviewer import format_set, review

HERE = Path(__file__).parent
PHRASE_CATS = {"ambiguous_term", "untestable"}


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower())) - {"the", "a", "an", "is", "are", "be", "should", "of", "to", "i", "can"}


def match_story(planted, findings):
    used, results = set(), []
    # phrase-based first, then story-level
    for p in sorted(planted, key=lambda p: p["category"] not in PHRASE_CATS):
        hit = None
        for i, f in enumerate(findings):
            if i in used:
                continue
            if p["category"] in PHRASE_CATS:
                pw = words(p["phrase"])
                if f["category"] in PHRASE_CATS and pw and len(pw & words(f.get("phrase", ""))) >= max(1, len(pw) / 2):
                    hit = i; break
            elif f["category"] == p["category"]:
                hit = i; break
        if hit is not None:
            used.add(hit)
        results.append({**p, "found": hit is not None})
    return results, len(findings) - len(used)


def main(version, holdout):
    sets = [s for s in json.loads((HERE / "data/story_sets.json").read_text())["sets"] if s["heldout"] == holdout]
    client = anthropic.Anthropic(api_key=api_key())
    runs, tot = [], {"planted": 0, "found": 0, "false_alarms": 0, "clean": 0, "extra": 0, "by_cat": {}}
    for s in sets:
        r = review(client, format_set(s["stories"]), version=version)
        print(s["name"], r["_usage"])
        got = {x["story_id"].split(":")[0].strip(): x for x in r.get("stories", [])}
        detail = []
        for st in s["stories"]:
            findings = got.get(st["id"], {}).get("findings", [])
            if not st["planted"]:
                fa = [f for f in findings if f["severity"] in ("high", "medium")]
                tot["clean"] += 1; tot["false_alarms"] += len(fa)
                detail.append({"story": st["id"], "clean": True, "false_alarms": fa, "low_findings": len(findings) - len(fa)})
                continue
            res, extra = match_story(st["planted"], findings)
            tot["extra"] += extra
            for p in res:
                c = tot["by_cat"].setdefault(p["category"], [0, 0]); c[0] += p["found"]; c[1] += 1
                tot["planted"] += 1; tot["found"] += p["found"]
            detail.append({"story": st["id"], "planted": res, "extra_findings": extra})
        runs.append({"set": s["name"], "review": r, "detail": detail})
    tot["recall"] = round(tot["found"] / tot["planted"], 3)
    out = HERE / "data" / f"eval_{version}{'_holdout' if holdout else ''}.json"
    out.write_text(json.dumps({"version": version, "holdout": holdout, "totals": tot, "runs": runs}, indent=1))
    print(json.dumps(tot, indent=1))
    for run in runs:
        for d in run["detail"]:
            for p in d.get("planted", []):
                if not p["found"]:
                    print("  MISSED", d["story"], p["category"], "|", p["phrase"])
            for f in d.get("false_alarms", []):
                print("  FALSE ALARM", d["story"], f["category"], f["severity"], "|", f["phrase"], "|", f["issue"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "v1", "holdout" in sys.argv)
