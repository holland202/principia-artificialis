"""Local readers for a single inventory quantity. No observation enters extraction."""

import json
from pathlib import Path
import re
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
WORDS = "zero one two three four five six seven eight nine".split()
NUM = r"(?:[1-9][0-9]?|0|" + "|".join(WORDS) + ")"
NUMBER = re.compile(NUM, re.ASCII | re.IGNORECASE)
TOKENS = re.compile(r"[a-z]+|[0-9]+|[^\w\s]", re.ASCII | re.IGNORECASE)
FORMAT = "stock-count-perceptron-v1"
MAX_TEXT = 8192
CURRENT = tuple(re.compile(p, re.ASCII) for p in (
    rf"(?P<n>{NUM}) sets? (?:available|on hand|in stock)(?: (?:now|today))?",
    rf"(?:on hand|current count|stock on hand|physical count|available now)\s*(?::|=| is )\s*(?P<n>{NUM})(?: sets?)?",
    rf"(?:we have|i counted|we counted) (?P<n>{NUM}) sets?(?: (?:on hand|in stock|today|on the shelf))?",
))
OTHER = re.compile(rf"(?:target|goal|order)\s*(?::|=| is )\s*{NUM}(?: sets?)?", re.ASCII)


class Mention(NamedTuple):
    value: int
    start: int
    end: int
    features: tuple[str, ...]


def number(token):
    return int(token) if token.isascii() and token.isdigit() else WORDS.index(token.lower())


def valid_report(text):
    return isinstance(text, str) and 0 < len(text) <= MAX_TEXT and bool(text.strip())


def features(tokens, index, question):
    left = tokens[max(0, index - 5):index]
    right = tokens[index + 1:index + 6]
    window = left + ["@"] + right
    keys = {"bias", "question=" + str(question)}
    for offset, token in enumerate(left, -len(left)):
        keys.add(f"{offset}:{token}")
    for offset, token in enumerate(right, 1):
        keys.add(f"+{offset}:{token}")
    keys.update("word=" + token for token in left + right)
    keys.update("pair=" + a + "/" + b for a, b in zip(window, window[1:]))
    return tuple(sorted(keys))


def mentions(text):
    if not valid_report(text):
        return []
    found = []
    # Preserve span offsets for inspection. All numeric identities and unit
    # inflections are masked in the features given to the learned reader.
    for clause in re.finditer(r"[^.;!?\n]+[.!?;]?", text):
        parts = list(TOKENS.finditer(clause.group()))
        tokens = [part.group().lower() for part in parts]
        masked = ["#" if NUMBER.fullmatch(t) else "set" if t == "sets" else t for t in tokens]
        for i, part in enumerate(parts):
            if NUMBER.fullmatch(part.group()):
                found.append(Mention(number(part.group()), clause.start() + part.start(),
                                     clause.start() + part.end(), features(masked, i, "?" in tokens)))
    return found


def unique(values):
    values = set(values)
    return next(iter(values)) if len(values) == 1 else None


def grammar(text):
    if not valid_report(text) or not text.isascii() or "?" in text:
        return None
    counts = []
    for clause in re.split(r"[.,;\n]", text.lower()):
        clause = " ".join(clause.split())
        if not clause:
            continue
        for rule in CURRENT:
            hit = rule.fullmatch(clause)
            if hit:
                counts.append(number(hit["n"]))
                break
        else:
            if not OTHER.fullmatch(clause):
                return None
    return unique(counts)


def valid_count(value):
    return type(value) is int and 0 <= value <= 99


class Reader:
    def __init__(self, weights=None):
        self.weights = weights

    @classmethod
    def load(cls, path=HERE / "weights.json"):
        try:
            model = json.loads(Path(path).read_bytes())
        except (OSError, ValueError, UnicodeError):
            return cls()
        if not isinstance(model, dict) or model.get("format") != FORMAT:
            return cls()
        weights = model.get("weights")
        if not isinstance(weights, dict) or not weights or not all(
            isinstance(key, str) and key and type(val) is int for key, val in weights.items()
        ):
            return cls()
        return cls(weights)

    def read(self, text):
        spans = mentions(text)
        choices = []
        diagnostics = []
        if self.weights is not None:
            for span in spans:
                score = sum(self.weights.get(key, 0) for key in span.features)
                if score > 0:
                    choices.append(span.value)
                diagnostics.append({"span": [span.start, span.end], "value": span.value,
                                    "margin_sum": score, "selected": score > 0})
        learned = unique(choices)
        parsed = grammar(text)
        return {
            "counts": {"first": spans[0].value if spans else None, "grammar": parsed,
                       "learned": learned, "agreement": learned if learned == parsed else None},
            "spans": diagnostics,
        }

    def review(self, text, observed):
        if self.weights is None:
            return {"decision": "WITHHOLD", "reason": "model_unavailable", "release": None}
        return decide(self.read(text)["counts"]["agreement"], observed)


def decide(extracted, observed):
    if not valid_count(observed):
        reason = "observation_missing_or_invalid"
    elif not valid_count(extracted):
        reason = "no_unique_supported_count"
    elif observed != extracted:
        reason = "count_mismatch"
    else:
        unit = "set" if extracted == 1 else "sets"
        return {"decision": "RELEASE", "reason": "count_matches",
                "release": {"count": extracted, "text": f"On hand: {extracted} {unit}."}}
    return {"decision": "WITHHOLD", "reason": reason, "release": None}


def review_generated(generate, task, observed, reader):
    """Return a bounded trace. Only the separate release field is publishable."""
    attempts = []
    prompt = task
    for attempt in range(2):
        draft = generate(prompt)
        review = reader.review(draft, observed)
        attempts.append({"draft": draft, "review": review})
        if review["release"] is not None or not valid_count(observed) or reader.weights is None:
            break
        if attempt == 0:
            prompt = (f"{task}\nPrevious draft: {draft}\nInventory reviewer: {review['reason']}. "
                      f"The separate stock check counted {observed} sets. "
                      "Give only the current count in the form 'On hand: N sets.'")
    return {"decision": review["decision"], "reason": review["reason"],
            "release": review["release"], "attempts": attempts}
