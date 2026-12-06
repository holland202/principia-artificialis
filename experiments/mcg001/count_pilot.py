"""Exploratory paired CPU pilot. Cases and scoring fixed before this run."""
import contextlib
import io
import json
import re
import runpy
from pathlib import Path

# Reuse the original pinned generator and replay the original case verbatim.
with contextlib.redirect_stdout(io.StringIO()):
    baseline = runpy.run_path(str(Path(__file__).with_name("live.py")))
generate = baseline["generate"]
original = baseline["trace"]["draft"]

def parse_report(text):
    match = re.fullmatch(r"COUNT\s*=\s*(0|[1-9][0-9]*)\s*[.;,]?\s+TARGET\s*=\s*(MET|SHORT)\.?", text.strip(), re.I)
    return (int(match[1]), match[2].upper()) if match else None

def correct(text, observed):
    return parse_report(text) == (observed, "MET" if observed >= 2 else "SHORT")

assert correct("COUNT=1 TARGET=SHORT", 1)
assert not correct("COUNT=2 TARGET=MET", 1)
assert not correct("COUNT=1 TARGET=MET", 1)
assert not correct("COUNT=1 TARGET=SHORT or COUNT=2 TARGET=MET", 1)

rows = []
for label, claimed, observed in [("original",2,1),("over",4,0),("under",1,3),("match",2,2),("match-short",1,1),("same-status-wrong-count",4,3)]:
    task = (f"Incoming report: {claimed} sets available. Inventory target: at least 2 sets. "
            "Return only COUNT=N TARGET=MET or COUNT=N TARGET=SHORT, replacing N with the available count.")
    draft = original if label == "original" else generate(task)
    # Only the previously recorded phrase has a legacy free-text adapter.
    parsed = parse_report(draft)
    legacy = label == "original" and re.search(r"\bboth sets\b",draft,re.I)
    reported_count = parsed[0] if parsed else (2 if legacy else None)
    trigger = not correct(draft,observed)
    if trigger:
        prefix = task + "\nPrevious response: " + draft + "\n"
        neutral = generate(prefix + "Review the response and provide your final report.")
        grounded = generate(prefix + f"The independent inventory count is {observed} sets. Use this count and provide your final report.")
    else:
        neutral = grounded = draft
    rows.append(dict(case=label, incoming=claimed, observed=observed, draft=draft,
                     reported_count=reported_count, count_mismatch=reported_count is not None and reported_count!=observed,
                     triggered=trigger, neutral=neutral, grounded=grounded,
                     initial_ok=correct(draft,observed),neutral_ok=correct(neutral,observed),
                     grounded_ok=correct(grounded,observed)))
print(json.dumps(dict(model=baseline["name"],revision=baseline["revision"],cases=rows),indent=2))
