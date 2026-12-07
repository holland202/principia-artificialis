"""An optional learned revision hint with a grammar-and-measurement release rule."""

import re

if __package__:
    from .reader import Reader, decide, valid_count, valid_report
else:
    from reader import Reader, decide, valid_count, valid_report


def hold(reason):
    return {"decision": "WITHHOLD", "reason": reason, "release": None}


class Controller:
    def __init__(self, reader=None):
        self.reader = Reader.load() if reader is None else reader

    def inspect(self, draft, observed):
        if self.reader.weights is None:
            return hold("model_unavailable"), None
        counts = self.reader.read(draft)["counts"]
        # The frozen grammar splits clauses on periods and commas. Punctuation
        # inside a numeral is not a clause boundary (e.g. "4.4 sets available").
        parsed = counts["grammar"]
        if parsed is not None and re.search(r"[0-9][.,][0-9]", draft):
            parsed = None
        return decide(parsed, observed), counts["learned"]

    def review(self, draft, observed):
        verdict, _ = self.inspect(draft, observed)
        return verdict

    def generate(self, writer, task, observed, *, include_hint=True):
        attempts = []
        if self.reader.weights is None:
            return dict(hold("model_unavailable"), attempts=attempts)
        if not valid_report(task):
            return dict(hold("invalid_task"), attempts=attempts)
        prompt = task
        for turn in range(2):
            try:
                draft = writer(prompt)
            except Exception as exc:
                attempts.append({"error_type": type(exc).__name__, "prompt": prompt})
                return dict(hold("generator_unavailable"), attempts=attempts)
            if not valid_report(draft):
                attempts.append({"error_type": "invalid_draft", "prompt": prompt})
                return dict(hold("invalid_draft"), attempts=attempts)
            verdict, candidate = self.inspect(draft, observed)
            attempts.append({"prompt": prompt, "draft": draft, "reader_candidate": candidate,
                             "review": verdict})
            if verdict["release"] is not None or not valid_count(observed) or turn == 1:
                break
            hint = (f" Unverified reading: {candidate} sets." if include_hint and candidate is not None
                    else "")
            prompt = (f"{task}\nPrevious draft: {draft}\nInventory reviewer: {verdict['reason']}."
                      f"{hint} The separate stock check counted {observed} sets. "
                      "Give only the current count in the form 'On hand: N sets.'")
        return dict(verdict, attempts=attempts)
