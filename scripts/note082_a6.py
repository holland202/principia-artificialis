"""note082 Amendment 6 (P12): stale versus wrong when only the numbers in a finding's line move.

Registered in research_notes/note082_veritas_library.md (commit 4cd1456) before this file existed.

  python scripts/note082_a6.py              constructed cases + a live, read-only re-observation of every
                                            admitted `reproduce` entry (runs 19 scripts; network for note058)
  python scripts/note082_a6.py --selftest   constructed cases and the rival only (deterministic; for CI)
  --sabotage                                 swap drift_class for the rival; A6-P1 must be REFUTED, exit 1

Writes nothing under library/. Prints one HELD / REFUTED / NOT RUN line per prediction, a VERDICT line and a
DIGEST over the classifications. Exit 0 when every prediction it ran HELD, 1 otherwise.
"""
import hashlib
import json
import os
import platform
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
import librarian as L  # noqa: E402

CLOCK = "2026-12-14T00:00:00Z"
WATCHED = "27be1da4cb66"
DIGITS = re.compile(r"\d+")


def _mask_after_verdict(line):
    """(prediction id, verdict word, rest with digit runs masked) or None if not a finding line."""
    m = L.FINDING.match(line)
    if not m:
        return None
    return (m.group(1), m.group(2), DIGITS.sub("#", line[m.end():].strip()))


def drift_class(kind, expected, obs):
    """The registered classifier: PASS / DRIFTED / FAILED / UNREACHABLE."""
    check = {"type": "reproduce"}
    if "unreachable" in obs:
        return "UNREACHABLE"
    if L.judge(check, obs, expected) == "PASS":
        return "PASS"
    if kind != "finding" or obs.get("rc") != 0:
        return "FAILED"
    want = _mask_after_verdict(expected.strip())
    if want is None:
        return "FAILED"
    for ln in obs.get("lines", []):
        if _mask_after_verdict(ln) == want:
            return "DRIFTED"
    return "FAILED"


def rival_class(kind, expected, obs):
    """The simplest rival (A6-P2): mask every digit everywhere, for every kind."""
    check = {"type": "reproduce"}
    if "unreachable" in obs:
        return "UNREACHABLE"
    if L.judge(check, obs, expected) == "PASS":
        return "PASS"
    if obs.get("rc") != 0:
        return "FAILED"
    want = DIGITS.sub("#", expected.strip())
    return "DRIFTED" if any(DIGITS.sub("#", ln) == want for ln in obs.get("lines", [])) else "FAILED"


C1 = "P2: CONFIRMED -- x (13 repos, 559 files)"
D1 = "P2: CONFIRMED -- x (14 repos, 602 files)"
HEX_A, HEX_B = "a" * 32 + "0" * 32, "b" * 32 + "1" * 32
CASES = [  # (case, kind, expected, observation, registered expectation)
    ("c1", "finding", C1, {"rc": 0, "lines": [D1]}, "DRIFTED"),
    ("c2", "finding", C1, {"rc": 0, "lines": ["P2: REFUTED -- x (13 repos, 559 files)"]}, "FAILED"),
    ("c3", "finding", C1, {"rc": 0, "lines": ["something else"]}, "FAILED"),
    ("c4", "finding", C1, {"rc": 1, "lines": [D1]}, "FAILED"),
    ("c5", "fact", "VERDICT 6 of 6 as registered", {"rc": 0, "lines": ["VERDICT 5 of 6 as registered"]}, "FAILED"),
    ("c6", "fact", "DIGEST " + HEX_A, {"rc": 0, "lines": ["DIGEST " + HEX_B]}, "FAILED"),
    ("c7", "finding", "P3: HELD (0.0123)", {"rc": 0, "lines": ["P4: HELD (0.0456)"]}, "FAILED"),
    ("c8", "finding", C1, {"rc": 0, "lines": ["P2 UNRUN (network unavailable)"]}, "FAILED"),
    ("c9", "finding", C1, {"rc": 0, "lines": [C1]}, "PASS"),
]


# Added after registration (review note library/chatgpt/014): not one of the 9 registered cases, not counted in
# the VERDICT and not in the DIGEST. A fact whose expected line is finding-shaped must not be DRIFTED. The crawler
# never makes one (0 of 95 reproduce entries in the ledger), so this guards the invariant rather than a seen input.
X1 = ("x1", "fact", C1, {"rc": 0, "lines": [D1]}, "FAILED")


def constructed(classify):
    return [(c, classify(k, e, o), want) for c, k, e, o, want in CASES]


def main(argv):
    sabotage = "--sabotage" in argv
    selftest = "--selftest" in argv
    classify = rival_class if sabotage else drift_class
    print("note082 A6 | %s | classifier %s%s | %s" % (
        L.VERSION, "rival (all digits, all kinds)" if sabotage else "drift_class",
        " (SABOTAGE)" if sabotage else "", "selftest" if selftest else "live"))
    print("  environment: Python %s, %s %s" % (platform.python_version(), platform.system(), platform.machine()))
    res = {}
    record = {}

    got = constructed(classify)
    for c, g, w in got:
        print("  A6-P1 %s: %s (registered %s)" % (c, g, w))
    res["A6-P1"] = all(g == w for _, g, w in got)
    record["constructed"] = {c: g for c, g, _ in got}

    rival = {c: g for c, g, _ in constructed(rival_class)}
    hidden = [c for c, g, w in constructed(drift_class) if w == "FAILED" and rival[c] == "DRIFTED"]
    print("  A6-P2 rival hides: %s" % (", ".join(hidden) or "none"))
    res["A6-P2"] = {"c5", "c7"} <= set(hidden)

    xg = classify(X1[1], X1[2], X1[3])
    x1_ok = xg == X1[4]
    print("  A6-X1 (post-registration guard, not a prediction) fact with a finding-shaped line: %s (want %s)" % (xg, X1[4]))

    if not selftest:
        cat = L.fold(L.read_ledger(), L.parse_iso(CLOCK))
        adm = [e for e in cat["entries"] if e.get("admitted_at") and e["check"]["type"] == "reproduce"]
        obs = L.Observer()
        rows = []
        for e in adm:
            o = obs.observe(e["check"])
            exp = e["check"]["expect_line"]
            j = "UNREACHABLE" if "unreachable" in o else L.judge(e["check"], o, exp)
            rows.append((e["id"], e["kind"], j, classify(e["kind"], exp, o), exp, o))
        fnd = [r for r in rows if r[1] == "finding"]
        fct = [r for r in rows if r[1] == "fact"]
        print("  admitted reproduce: %d findings, %d facts, %d scripts run" % (len(fnd), len(fct), len(obs._cache)))
        for r in rows:
            if r[2] != "PASS" or r[3] != "PASS":
                print("  %s %-7s 1.8 %-11s A6 %-11s expected: %s" % (r[0], r[1], r[2], r[3], r[4]))
                if r[0] == WATCHED or r[3] != "DRIFTED":
                    shown = [ln for ln in r[5].get("lines", []) if ln[:3] == r[4][:3]] or r[5].get("lines", [])[-3:]
                    print("      rc %s; observed: %s" % (r[5].get("rc"), " | ".join(shown)[:300] or r[5].get("unreachable")))
        record["live"] = {r[0]: [r[2], r[3]] for r in rows}

        w = next((r for r in rows if r[0] == WATCHED), None)
        w_unrun = w is not None and any(re.match(r"^\s*P2\b.*UNRUN", ln) for ln in w[5].get("lines", []))
        res["A6-P3"] = None if (w is None or w_unrun) else (w[3] == "DRIFTED")

        res["A6-P4"] = sum(r[3] == "FAILED" for r in fnd) == 0
        six = {r[0] for r in fnd if re.search(r"\d", r[4][L.FINDING.match(r[4]).end():])}
        drifted = {r[0] for r in fnd if r[3] == "DRIFTED"}
        need_one = res["A6-P3"] is not None
        res["A6-P5"] = drifted <= six and (len(drifted) >= 1 or not need_one)
        n18 = sum(r[2] == "FAIL" for r in fnd)
        n_d, n_f = len(drifted), sum(r[3] == "FAILED" for r in fnd)
        n_u = sum(r[3] == "UNREACHABLE" for r in fnd)
        print("  findings: 1.8 FAIL %d; A6 DRIFTED %d, FAILED %d, UNREACHABLE %d; digit-after-verdict lines %d"
              % (n18, n_d, n_f, n_u, len(six)))
        res["A6-P6"] = n18 == n_d + n_f and n_u == 0
        res["A6-P7"] = all(r[2] == "PASS" for r in fct) and len(fct) == 19
        print("  facts: %d PASS of %d" % (sum(r[2] == "PASS" for r in fct), len(fct)))
    else:
        for p in ("A6-P3", "A6-P4", "A6-P5", "A6-P6", "A6-P7"):
            res[p] = None

    n = 0
    for p in ("A6-P1", "A6-P2", "A6-P3", "A6-P4", "A6-P5", "A6-P6", "A6-P7"):
        v = res[p]
        print("  %s  %s" % (p, "NOT RUN" if v is None else ("HELD" if v else "REFUTED")))
        n += bool(v)
    ran = sum(v is not None for v in res.values())
    print("VERDICT %d of %d as registered" % (n, 7))
    print("DIGEST", hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest())
    return 0 if n == ran and (x1_ok or sabotage) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
