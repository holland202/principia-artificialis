"""note082 Amendment 10 (P16), C9: probes of examiner 5 outside the registered controls (self-tested, not scored).

Each probe has the answer its author expected, typed before the first run. A probe that comes out differently is
printed as DIFFERS and kept. A finding becomes a control only in a later clarification.

  python scripts/note082_a10_c9_probes.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_attack as A  # noqa: E402  (its process isolation, unchanged)
import note082_a10_c8_manifest as G  # noqa: E402


def ledger(*extra, **changed):
    """The base ledger with some lines changed (row_N=bytes) and lines added at the end."""
    lines = list(G.LEDGER)
    for k, v in changed.items():
        lines[int(k[4:])] = v
    return dict(G.FILES, **{"ledger.jsonl": b"".join(x + b"\n" for x in lines + list(extra))})


def quarantine(base_row, at, **entry):
    r = json.loads(G.LEDGER[base_row])
    r["at"] = at
    r["entry"].update(entry)
    return r


def text(r):
    return G.canon(r).encode()


def contract(files, **change):
    c = json.loads(files["contract.json"])
    c.update(change)
    return dict(files, **{"contract.json": text(c)})


def with_log_row(row):
    """A third policy-log row, and d10 citing all three with the right digest."""
    log = list(G.LOG) + [text(row)]
    d10 = json.loads(G.LEDGER[16])
    d10["plog"] = [3, G.sha(b"".join(x + b"\n" for x in log))]
    return dict(ledger(row_16=text(d10)), **{"policy_log.jsonl": b"".join(x + b"\n" for x in log)})


def with_check_of_s38t(between):
    """C9.1's S38t (a conflict on e2, then a CHECK of e2 with every pin right) with one more line between the two."""
    with open(os.path.join(ROOT, "results", "note082", "a10", "c9", "c9_1.json"), encoding="utf-8") as fh:
        f = G.apply_edit(next(c["fixture"]["edit"] for c in json.load(fh)["semantic_controls"] if c["id"] == "S38t"))
    lines = f["ledger.jsonl"].split(b"\n")[:-1]
    return dict(f, **{"ledger.jsonl": b"".join(x + b"\n" for x in lines[:18] + [between] + lines[18:])})


def main():
    e1, e2, old, d10 = "446eeca45b1b", "12f0367ec078", "2f96f13318d2", "cab356848b08"
    t = "2026-12-16T03:00:00Z"
    q = quarantine(2, t)
    turned = json.dumps({k: q[k] for k in reversed(list(q))}, separators=(", ", ": ")).encode()
    first = json.dumps(q["entry"]["claim"])
    escaped = text(q).replace(first.encode(), ('"\\u%04x' % ord(q["entry"]["claim"][0]) + first[2:]).encode())
    fresh = dict(quarantine(2, t), id="aaaaaaaaaaaa")

    def new(at, **extra):
        r = json.loads(json.dumps(fresh))
        r["at"] = at
        r["entry"].update(extra)
        return text(r)

    def deep(n):
        a, b = new(t).decode()[:-2], new("2026-12-16T04:00:00Z").decode()[:-2]
        nest = "[" * n + "]" * n
        # the entry is the last object but not the last key, so the extra key goes in front of its first one
        put = lambda s: s.replace('"entry":{', '"entry":{"a":%s,' % nest, 1).encode() + b'"}'  # noqa: E731
        return ledger(put(a), put(b))

    legacy = json.loads(G.LEDGER[0])
    legacy_same = dict(legacy, at=t)
    legacy_other = json.loads(json.dumps(legacy_same))
    legacy_other["entry"]["title"] = "another title"
    check = json.loads(G.LEDGER[10])
    check["at"] = "2026-12-16T05:00:00Z"
    e2_other = text(quarantine(3, t, title="another title"))
    e2_again = text(quarantine(3, "2026-12-16T04:00:00Z"))
    whole = G.FILES["ledger.jsonl"]
    probes = [
        ("e1 again, keys in another order and with spaces", ledger(turned), "exit 0 " + json.dumps([[17, "QUARANTINE", e1, "RECORD"]])),
        ("e1 again, one letter written as an escape", ledger(escaped), "exit 0 " + json.dumps([[17, "QUARANTINE", e1, "RECORD"]])),
        ("a new id with 1, then with 1.0", ledger(new(t, x=1), new("2026-12-16T04:00:00Z", x=1.0)),
         "exit 1 " + json.dumps([[17, "QUARANTINE", "aaaaaaaaaaaa", "RECORD"], [18, "QUARANTINE", "aaaaaaaaaaaa", "IDENTITY_CONFLICT"]])),
        ("a legacy entry again after the boundary, the same", ledger(text(legacy_same)), "exit 0 " + json.dumps([[17, "QUARANTINE", old, "RECORD"]])),
        ("a legacy entry again after the boundary, another title", ledger(text(legacy_other)),
         "exit 1 " + json.dumps([[17, "QUARANTINE", old, "IDENTITY_CONFLICT"]])),
        ("e2 in conflict, then its first entry again", ledger(e2_other, e2_again),
         "exit 1 " + json.dumps([[17, "QUARANTINE", e2, "IDENTITY_CONFLICT"], [18, "QUARANTINE", e2, "RECORD"]])),
        ("the same, then a CHECK of e2 (the taint stays)", ledger(e2_other, e2_again, text(check)), "last row BLOCKED"),
        ("  added after that one differed: a CHECK with the right pins", with_check_of_s38t(e2_again), "last row BLOCKED"),
        ("a log row that is no POLICY, written later, cited by d10", with_log_row({"at": "2026-12-31T00:00:00Z", "event": "NOTE", "id": "x"}),
         "exit 1 " + json.dumps([[16, "REJECT", d10, "RETROACTIVE"]])),
        ("a log row without a real time, cited by d10", with_log_row({"at": "soon", "event": "NOTE", "id": "x"}), "exit 0 []"),
        ("the boundary at the ledger's last line", contract(dict(G.FILES), boundary={"lines": 17, "sha256": G.sha(whole)}), "exit 3, every row UNPINNED"),
        ("the boundary at 0", contract(dict(G.FILES), boundary={"lines": 0, "sha256": G.sha(b"")}),
         "exit 1 " + json.dumps([[0, "QUARANTINE", old, "RECORD"], [1, "ADMIT", old, "MISSING"]])),
    ] + [("two equal entries nested %d deep" % n, deep(n), "canonical output, never a pass by silence") for n in (50, 500, 900, 960, 990, 3000, 20000)]
    print("note082 A10 C9 probes (self-tested, not registered, not scored): %d on examiner 5, Python %d.%d" % ((len(probes),) + sys.version_info[:2]))
    differs = silent = 0
    for label, files, want in probes:
        got = A.run(files)
        if want == "last row BLOCKED":
            ok = got.endswith('"BLOCKED"]]')
        elif want == "exit 3, every row UNPINNED":
            ok = got.startswith("exit 3 ") and got.count("UNPINNED") == 15  # rows 0 and 1 equal the base and are not printed
        elif want.startswith("canonical output"):
            ok = "TRACEBACK" not in got and "NO CANONICAL" not in got and ('"RECORD"' in got or '"ERROR"' in got or '"MALFORMED"' in got)
        else:
            ok = got == want
        differs += not ok
        silent += "TRACEBACK" in got or "NO CANONICAL" in got
        print("  %-8s %-58s %s" % ("ok" if ok else "DIFFERS", label, got[:210]))
    print("as typed: %d of %d; without canonical output: %d" % (len(probes) - differs, len(probes), silent))
    return 0 if not differs else 1


if __name__ == "__main__":
    sys.exit(main())
