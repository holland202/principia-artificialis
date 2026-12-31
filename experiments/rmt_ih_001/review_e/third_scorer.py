"""Eight verdicts of part E, written from the text of REGISTRATION_E.md only (table of predictions, criterion). Third reading, by Claude Duet, 2026-12-31.
It shares no line with check_e.py. Claude Duet also wrote the registration and the first scorer, so this is a self-test."""


def score(panel, need=5, donor_floor=None):
    """panel: {arm: {seed: rows}}. Returns {name: bool}."""
    held = {}
    enough = lambda flags: sum(flags) >= need
    layer_head = [(0, 0), (0, 1), (1, 0), (1, 1)]

    def copies(end):
        return [(l, h) for l, h in layer_head if end["content"][l][h] >= 0.3 and end["follow"][l][h] >= 0.3]

    def largest_fall(steps, values):
        """All pairs (maximum before, value after); the first of the largest falls, and the earliest place of its maximum."""
        best, at = 0.0, steps[0]
        for j in range(len(values)):
            peak = max(values[: j + 1])
            if peak - values[j] > best: best, at = peak - values[j], steps[values.index(peak)]
        return best, at

    def e1(rows):
        found = copies(rows[-1])
        return rows[-1]["acc"] >= 0.7 and len(found) >= 1 and all(l == 1 for l, _ in found)

    def none_by_content(rows): return all(rows[-1]["content"][l][h] < 0.1 for l, h in layer_head)

    def e4(rows):
        b = rows[-1]["borrowed"]["layer 2"]
        return (rows[-1]["acc"] >= 0.7 and b["same length"] >= 0.9 * b["own"] and b["other length"] <= 0.15 and (donor_floor is None or b["own"] >= donor_floor))

    def e6(rows):
        found, steps = copies(rows[-1]), [r["step"] for r in rows]
        good = []
        for l, h in found:
            size, peak_step = largest_fall(steps, [r["top"][2 * l + h] for r in rows])
            onset = min(r["step"] for r in rows if r["follow"][l][h] >= 0.15)
            good.append(size >= 0.5 and -60 <= peak_step - onset <= 60)
        return len(found) >= 1 and all(good)

    def e7(rows):
        mean = [(r["top"][0] + r["top"][1] + r["top"][2] + r["top"][3]) / 4 for r in rows]
        return largest_fall([r["step"] for r in rows], mean)[0] >= 0.5 and none_by_content(rows) and rows[-1]["fixed_acc"] >= 0.95

    rep, fix, shu = (list(panel[a].values()) for a in ("repeat", "fixed", "shuffled"))
    held["E1"] = enough([e1(r) for r in rep])
    held["E2"] = enough([r[-1]["fixed_acc"] >= 0.95 and none_by_content(r) for r in fix])
    held["E3"] = enough([r[-1]["gain"] >= 0.8 and none_by_content(r) for r in shu])
    held["E4"] = enough([e4(r) for r in rep])
    held["E5"] = enough([r[-1]["acc"] >= 0.7 and r[-1]["blind"]["acc"] <= 0.15 and all(v <= 0.15 for v in r[-1]["blind"]["follow"]) for r in rep])
    held["E6"] = enough([e6(r) for r in rep])
    held["E7"] = enough([e7(r) for r in fix])
    last = lambda r: (r[-1]["top"][2] + r[-1]["top"][3]) / 2
    held["E8"] = all(last(a) < last(b) for a in rep for b in fix)
    return held
