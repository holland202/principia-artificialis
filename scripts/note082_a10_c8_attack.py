"""note082 Amendment 10, C8 W5 attack on examiner 4 (self-tested by its author, Claude; not registered, not scored).

Inputs outside the registered manifest, chosen after the build to look for tracebacks and silent acceptances. Each
probe prints the examiner's exit and the rows that differ from the base. Nothing here is a prediction; a finding
becomes a registered control only in a later clarification.

  python scripts/note082_a10_c8_attack.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_manifest as G  # noqa: E402

EXAMINER = os.path.join(ROOT, "library", "examiner.py")


def run(files, contract="contract.json"):
    d = tempfile.mkdtemp(prefix="c8a_")
    try:
        for p, b in files.items():
            full = os.path.join(d, p)
            if b is None:
                os.makedirs(full, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "wb") as fh:
                fh.write(b)
        r = subprocess.run([sys.executable, "-I", EXAMINER, os.path.join(d, contract), "--json"],
                           capture_output=True, text=True, timeout=120, cwd=d)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    tb = "Traceback" in r.stderr
    out = r.stdout.strip()
    if out.startswith("NO_RESULT"):
        return "exit %d %s%s" % (r.returncode, out, " TRACEBACK" if tb else "")
    try:
        rows = json.loads(out)["rows"]
    except (ValueError, KeyError):
        return "exit %d NO CANONICAL OUTPUT%s" % (r.returncode, " TRACEBACK" if tb else "")
    diff = [r2 for r2 in rows if G.BASE_ROWS.get(r2[0]) != r2[1:]]
    return "exit %d %s%s" % (r.returncode, json.dumps(diff), " TRACEBACK" if tb else "")


def ledger_with(i, text):
    f = dict(G.FILES)
    lines = list(G.LEDGER)
    if i == len(lines):
        lines.append(text)
    else:
        lines[i] = text
    f["ledger.jsonl"] = b"".join(x + b"\n" for x in lines)
    return f


def rec_line(i, change):
    r = json.loads(G.LEDGER[i])
    change(r)
    return G.canon(r).encode()


def main():
    probes = []
    d10 = G.D["d10"]
    probes.append(("lone surrogate escape in d10's extra key (G3)",
                   ledger_with(d10, G.LEDGER[d10][:-1] + b',"x":"\\ud800"}')))
    probes.append(("100000-deep nested list in d10's extra key",
                   ledger_with(d10, G.LEDGER[d10][:-1] + b',"x":' + b"[" * 100000 + b"]" * 100000 + b"}")))
    probes.append(("d10 plog digest not hex", ledger_with(d10, rec_line(d10, lambda r: r.update(plog=[2, "zz"])))))
    probes.append(("d10 plog count 2**70", ledger_with(d10, rec_line(d10, lambda r: r.update(plog=[2 ** 70, "x"])))))
    probes.append(("CRLF on d10's line (G2)", ledger_with(d10, G.LEDGER[d10] + b"\r")))
    probes.append(("d10 id with an LF inside", ledger_with(d10, rec_line(d10, lambda r: r.update(id="cab3\n56848b08")))))
    f = dict(G.FILES)
    oid = json.loads(G.LEDGER[d10])["obs"]
    del f["observations/%s.json" % oid]
    f["observations/%s.json" % oid] = None  # a directory where the observation file should be
    probes.append(("d10's observation path is a directory", f))
    f = dict(G.FILES)
    del f["policy_log.jsonl"]
    f["policy_log.jsonl"] = None
    probes.append(("policy log path is a directory", f))
    f = dict(G.FILES)
    c = json.loads(f["contract.json"])
    c["code_allowlist"] = [x.upper() for x in c["code_allowlist"]]
    f["contract.json"] = G.canon(c).encode()
    probes.append(("code_allowlist in uppercase hex", f))
    f = dict(G.FILES)
    c = json.loads(f["contract.json"])
    c["ledger"] = "../outside.jsonl"
    f["contract.json"] = G.canon(c).encode()
    probes.append(("contract ledger path outside the fixture (absent there)", f))
    f = dict(G.FILES)
    c = json.loads(f["contract.json"])
    c["boundary"]["lines"] = -1
    f["contract.json"] = G.canon(c).encode()
    probes.append(("contract boundary.lines -1", f))
    f = dict(G.FILES)
    c = json.loads(f["contract.json"])
    c["boundary"]["lines"] = 99
    f["contract.json"] = G.canon(c).encode()
    probes.append(("contract boundary.lines beyond the ledger", f))
    probes.append(("ledger is empty", dict(G.FILES, **{"ledger.jsonl": b""})))
    probes.append(("QUARANTINE of e1 repeated at row 17 with a different claim",
                   ledger_with(17, rec_line(2, lambda r: r["entry"].update(claim="another claim")))))
    print("note082 A10 C8 W5 attack (self-tested, unregistered): %d probes on examiner 4" % len(probes))
    tracebacks = 0
    for label, files in probes:
        res = run(files)
        tracebacks += "TRACEBACK" in res or "NO CANONICAL" in res
        print("  %-58s %s" % (label, res[:300]))
    print("probes ending without canonical output: %d" % tracebacks)
    return 0


if __name__ == "__main__":
    sys.exit(main())
