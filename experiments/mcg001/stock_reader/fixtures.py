"""Frozen, author-labeled case matrices. Inference never imports this module."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORDS = "zero one two three four five six seven eight nine".split()
SEALS = {
    "train": "fc8e891d9b71afc6cbaee30181d120d14b61b7e37bb2a552f881c537622257e5",
    "challenge": "fc61293ac1b41f59310ce659ba17da0ab34b200fc4a129f21be22e2752d7f2d0",
}


def cases(split, path=None):
    raw = (path or HERE / f"{split}.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SEALS[split]:
        raise ValueError(f"{split} fixture differs from its registered identity")
    spec = json.loads(raw)
    result = []
    for family, target, template in spec["templates"]:
        for a, b in spec["counts"]:
            text = template.format(a=a, b=b, A=WORDS[a], B=WORDS[b],
                                   ua="set" if a == 1 else "sets", ub="set" if b == 1 else "sets")
            result.append({"family": family, "a": a, "b": b, "gold": a if target == "a" else None,
                           "text": text})
    return result
