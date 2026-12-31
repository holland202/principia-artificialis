"""What does the scorer of #349 still accept? Made-up panels from its own test file, one change each. No training."""
import copy
import sys

sys.path.insert(0, sys.argv[1])
import check_e as c
import test_check_e as t


def rc(change, *options, recorded=None):
    docs = t.panel(); docs = change(docs) or docs
    if recorded is not None: c.RECORDED = recorded
    try: code, text = t.run(docs, *options)
    finally: c.RECORDED = {}
    return code, text.count("HELD"), text.strip().splitlines()[-1][:70]


def twin(docs):
    a = [d for d in docs if d["arm"] == "repeat"]; a[1]["rows"] = copy.deepcopy(a[0]["rows"])
def note(docs):
    for d in docs: d["lr"] = 1e-3
def rounding(docs): docs[0]["rows"][-1]["follow"][1][0] = 1.0000001
def wrong_even(docs): docs[0]["rows"][3]["even"] = float("nan")
def text_arm(docs): docs[0]["arm"] = ["repeat"]
def none_rows(docs): docs[0]["rows"] = None
def neg_zero(docs): docs[0]["gap"] = -0.0
def edge_gap(docs): docs[0]["gap"] = 1e-4
def over_gap(docs): docs[0]["gap"] = 1.0000001e-4
def extra(docs): docs[0]["rows"][-1]["borrowed"]["layer 2"]["own"] = 0.0
for name, change in [("untouched", lambda d: None), ("the same trace under two seed labels", twin), ("another learning rate noted in the files", note), ("a share of 1.0000001 from rounding", rounding),
                     ("a value nobody scores is NaN", wrong_even), ("arm is a list", text_arm), ("rows missing", none_rows), ("gap exactly at the bar", edge_gap), ("gap just above it", over_gap), ("one model without own accuracy", extra)]:
    print(f"{name:45}", rc(change))
print("pins that are incomplete, first score all held:", rc(lambda d: None, recorded={"E1": True}))
print("never pinned:", rc(lambda d: None), "-> exit 0, so a test run stays green although nothing was written down")
