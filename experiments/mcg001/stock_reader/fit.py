"""Fit the count reader from zeros using only the registered training split."""

from collections import Counter
import hashlib
import json
import random

from fixtures import cases
from reader import FORMAT, HERE, mentions


def fit():
    examples = cases("train")
    weights = Counter()
    total = Counter()
    rng = random.Random(2718)
    for _ in range(8):
        rng.shuffle(examples)
        for row in examples:
            for span in mentions(row["text"]):
                positive = sum(weights[key] for key in span.features) > 0
                delta = int(span.value == row["gold"]) - int(positive)
                if delta:
                    for key in span.features:
                        weights[key] += delta
                total.update(weights)
    # The common positive divisor of the average does not change its sign.
    return {"format": FORMAT, "weights": {k: n for k, n in sorted(total.items()) if n}}


if __name__ == "__main__":
    model = fit()
    raw = (json.dumps(model, sort_keys=True, indent=2) + "\n").encode()
    (HERE / "weights.json").write_bytes(raw)
    print("features", len(model["weights"]), "bytes", len(raw), "sha256", hashlib.sha256(raw).hexdigest())
