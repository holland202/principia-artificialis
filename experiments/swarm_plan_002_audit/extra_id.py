"""Open A1 diagnosis only. ChatGPT (OpenAI GPT-6.2), direction only."""
from unittest.mock import patch
from pathlib import Path
import runpy

import csv_audit as a
import verify as v


def subset(module, old, new):
    source = Path(module.__file__).read_text(encoding="utf8")
    if source.count(old) != 1:
        raise RuntimeError(old)
    copy = {"__file__": module.__file__, "__name__": "subset"}
    exec(compile(source.replace(old, new), module.__file__, "exec"), copy)
    return copy


def observe(call, *args):
    try:
        call(*args)
    except ValueError as error:
        return str(error)
    return "accepted"


data = v.inputs(v.ROOT)[v.RAW]
original = runpy.run_path(str(v.ROOT / v.RUN))
extra = dict(a.predictions(a.compare(a.read(data))[0]), P11=True)
both = dict(original, judge=lambda totals: dict(extra))
csv_copy = subset(a, "answers.keys() != expected", "not expected.issubset(answers)")
gate_copy = subset(v, "set(answers) ==", "set(answers) >=")
csv_copy["predictions"] = lambda totals: dict(extra)
with patch.object(a, "predictions", return_value=dict(extra)):
    print("agreement-only rival:", a.predictions(None) == both["judge"](None))
    print("csv-only:", observe(a.check, data), "/", observe(csv_copy["check"], data))
    for label, first in (("local", original), ("both", both)):
        print(label, observe(v.accounting, data, first), "/",
              observe(gate_copy["accounting"], data, first))
