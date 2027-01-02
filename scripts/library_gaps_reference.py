"""LIBRARY-GAPS-001: three gaps that ChatGPT found, before and after the repair. Registered in docs/LIBRARY-GAPS-001_PREREG.md.

  python scripts/library_gaps_reference.py              P1 to P4 and the planted defects; exit 0 only if all hold (seconds)
  python scripts/library_gaps_reference.py --sabotage   the same cases on the code before the repair; must exit 1
  python scripts/library_gaps_reference.py --note089    P5's second half: note 089's script with the proposed librarian in memory
  python scripts/library_gaps_reference.py --patch      print the proposed librarian as a diff. It is a proposal and in force nowhere

No network. Stand-ins: GitHub's answers, the approval, arXiv's feeds, and for W the programs python and sleep. Scratch copies only.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import note089_reference as N  # noqa: E402

R = N.R
BASE = "376a9bb"  # main before the repair
FLOW = os.path.join(".github", "workflows", "library-grow.yml")
STEP = "push a review branch"
PROPOSED = [  # librarian 1.16: exactly one id and one title in each entry. Waits for the owner's sentence
    ('VERSION = "librarian 1.15"', 'VERSION = "librarian 1.16"'),
    ('''        name, title = e.find(ATOM + "id").text.strip().rsplit("/abs/", 1)[-1], e.find(ATOM + "title")
''', '''        ids, given = e.findall(ATOM + "id"), e.findall(ATOM + "title")
        if len(ids) != 1 or len(given) != 1:  # which of two is meant, nobody can tell (LIBRARY-GAPS-001)
            raise ValueError("an entry of arXiv's answer has %d ids and %d titles" % (len(ids), len(given)))
        name, title = ids[0].text.strip().rsplit("/abs/", 1)[-1], given[0]
''')]


def before(*parts):
    return R.git("%s:%s" % (BASE, "/".join(parts)))


# --------------------------------------------------------------------------------------------- L: which proposal was approved?

def l_case(case, tool):
    s = R.approval_shelf(tool)
    lib, answers = s.lib, {}

    def get(path):
        return dict(answers[path[-1]], html_url=R.PR[:-1] + path[-1])

    def propose(at):
        return R.quiet_main(s.A, ["propose"], now=at)[1].strip().splitlines()[-1]

    def approve(n, day):
        line, t = propose("2026-12-%dT00:00:00Z" % day), "2026-12-%dT00:10:00Z" % day
        answers[n] = R.said(line, created_at=t, updated_at=t)
        code, text = R.quiet_main(s.A, ["record", R.PR[:-1] + n], get=get, now="2026-12-%dT00:20:00Z" % day)
        assert code == 0, text
        return line.split()[-1]

    def bend(pid, name):
        kept = json.loads(R.read(lib, "approvals", pid + ".json"))
        kept.update(proposal=name) if name else kept.pop("proposal")
        R.write(R.canon(kept).encode(), lib, "approvals", pid + ".json")

    first = approve("1", 24)
    if case in ("L5", "L6"):
        R.write(b"{}", lib, "mutable.json")
        second = approve("2", 25)
    ids = [json.loads(x)["id"] for x in R.read(lib, "policy_log.jsonl").splitlines()]
    if case == "L1":
        other = propose("2026-12-25T00:00:00Z").split()[-1]
        assert other != first
        bend(ids[0], other)
    elif case == "L2":
        bend(ids[0], None)
    elif case == "L3":
        R.write(R.read(lib, "examiner.py") + b"\n# nobody approved this examiner\n", lib, "examiner.py")
        assert R.quiet_main(s.A, ["check"], get=get, now=R.T_LATE)[0] == 1, "control: with an honest pointer the new examiner is noticed"
        bend(ids[0], propose("2026-12-25T00:00:00Z").split()[-1])
    elif case == "L4":
        path = os.path.join(lib, "proposals", first + ".json")
        R.write(R.canon(dict(json.loads(R.read(path)), resolvers=["Somebody Else"])).encode(), path)
    elif case == "L5":
        bend(ids[0], second)
    code, text = R.quiet_main(s.A, ["check"], get=get, now=R.T_LATE)
    return code, "; ".join(re.sub(r"\b([0-9a-f]{4})[0-9a-f]{60}\b", r"\1...", x) for x in text.strip().splitlines())


# ------------------------------------------------------------------------------------------ W: is the approval looked at again?

def step_of(raw):
    """The shell text of the publishing step, read out of the workflow file."""
    text = raw.decode()
    part = text[text.index("      - name: " + STEP):]
    body = part[part.index("        run: |\n") + len("        run: |\n"):].split("\n      - ")[0]
    return "\n".join(x[10:] for x in body.splitlines()).replace("${{ steps.examiner.outputs.code }}", "0")


def w_case(answers, raw):
    d = tempfile.mkdtemp(prefix="w_", dir=R.SCRATCH)
    work, bin_, count = os.path.join(d, "work"), os.path.join(d, "bin"), os.path.join(d, "count")

    def git(*a, cwd=work):
        return subprocess.run(["git"] + list(a), cwd=cwd, capture_output=True, text=True, check=True).stdout
    git("init", "-q", "--bare", os.path.join(d, "origin"), cwd=d)
    git("init", "-q", work, cwd=d)
    git("remote", "add", "origin", os.path.join(d, "origin"))
    git("checkout", "-q", "-b", "main")  # since #380 the step compares the ledger with main and asks the growth guard
    R.write(b"before the run\n", work, "library", "ledger.jsonl")
    git("add", "library")
    git("-c", "user.name=stand-in", "-c", "user.email=stand-in@example.invalid", "commit", "-q", "-m", "main")
    git("push", "-q", "origin", "main")
    for f in ("ledger.jsonl", "catalog.json", os.path.join("observations", "x.json")):
        R.write(b"decided\n", work, "library", f)
    R.write(b"0", count)
    R.write(('''#!/bin/bash
[ "$*" = "library/growth_guard.py" ] && exec "%s" "%s"  # the real guard, on the scratch repository
[ "$*" = "library/approve.py check" ] || { echo "unexpected: python $*" >&2; exit 99; }
n=$(cat %s); echo $((n+1)) > %s; a=(%s); exit "${a[$n]}"
''' % (sys.executable, os.path.join(R.LIB, "growth_guard.py"), count, count, " ".join(map(str, answers)))).encode(), bin_, "python")
    R.write(b"#!/bin/bash\n", bin_, "sleep")
    for f in ("python", "sleep"):
        os.chmod(os.path.join(bin_, f), 0o755)
    env = dict(os.environ, PATH=bin_ + os.pathsep + os.environ["PATH"])
    r = subprocess.run(["bash", "-e", "-o", "pipefail", "-c", step_of(raw)], cwd=work, env=env, capture_output=True, text=True)
    pushed = "library-growth/" in git("ls-remote", "origin")
    return pushed, r.returncode == 0, int(R.read(count))


# --------------------------------------------------------------------------------------------------- T: one entry, one id, one title

def entry(ids, titles):
    return ("<entry>%s%s</entry>" % ("".join("<id>http://arxiv.org/abs/%s</id>" % i for i in ids), "".join("<title>%s</title>" % t for t in titles)))


def atom(*entries):
    return ('<feed xmlns="http://www.w3.org/2005/Atom">%s</feed>' % "".join(entries)).encode()


def t_case(case, librarian):
    """(what the re-check says, what the door says). The library's title is N.S."""
    p, papers, spoilt = "2601.00001", {"2601.00001": [N.S]}, {}
    if case == "T0b":
        papers = {p: [N.T]}
    elif case in ("T1", "T2"):
        spoilt = {(p, 1): atom(entry([p + "v1"], [N.S, N.T] if case == "T1" else [N.T, N.S]))}
    elif case == "T3":
        spoilt = {(p, 1): atom(entry([p + "v1", "2601.00002v1"], [N.S]))}
    elif case == "T4":
        papers = {p: [N.S, N.T]}
        spoilt = {(p, 2): atom(entry([p + "v1"], [N.S, N.U]))}
    s = N.shelf([N.paper(p, N.S)], librarian)
    again = N.said(N.run(s, N.Arxiv(papers, spoilt)), s)[p]
    d = N.shelf([N.paper(p, N.S)], librarian, admitted=False)
    made = N.said(N.run(d, N.Arxiv(papers, spoilt), "admit_pending"), d)
    return again, made.get(p, "nothing decided")


L_TODAY = {"L0": 0, "L1": 0, "L2": 1, "L3": 0, "L4": 1, "L5": 0, "L6": 0}
L_AFTER = {"L0": 0, "L1": 1, "L2": 1, "L3": 1, "L4": 1, "L5": 1, "L6": 0}
W_CASES = {"W0": [0], "W1": [1], "W2": [2, 2, 2], "W3": [2, 0]}
W_AFTER = {"W0": True, "W1": False, "W2": False, "W3": True}
T_TODAY = {"T0": "PASS", "T0b": "FAIL", "T1": "PASS", "T2": "FAIL", "T3": "PASS", "T4": "RENAMED"}
T_AFTER = {"T0": "PASS", "T0b": "FAIL", "T1": "UNREACHABLE", "T2": "UNREACHABLE", "T3": "UNREACHABLE", "T4": "UNREACHABLE"}
DOOR = {"PASS": "ADMIT", "FAIL": "REJECT_CHECK_FAILED", "RENAMED": "REJECT_CHECK_FAILED", "UNREACHABLE": "UNREACHABLE"}


def l_all(tool, want, show=True):
    bad = []
    for c in want:
        code, text = l_case(c, tool)
        bad += [c] * (code != want[c])
        if show:
            print("  %s exit %d  %-165s %s" % (c, code, text[:165], "as registered" if code == want[c] else "DIFFERS"))
    return bad


def w_all(raw, want, show=True):
    bad = []
    for c, answers in W_CASES.items():
        pushed, green, asked = w_case(answers, raw)
        good = (pushed, green) == (want[c], want[c])
        bad += [c] * (not good)
        if show:
            print("  %s the check says %-9s %-11s step %-5s asked %d time(s)  %s" % (
                c, ",".join(map(str, answers)), "pushed" if pushed else "not pushed", "green" if green else "red", asked, "as registered" if good else "DIFFERS"))
    return bad


def t_all(librarian, want, show=True):
    bad = []
    for c in want:
        again, door = t_case(c, librarian)
        good = (again, door) == (want[c], DOOR[want[c]])
        bad += [c] * (not good)
        if show:
            print("  %-3s re-check %-12s door %-20s %s" % (c, again, door, "as registered" if good else "DIFFERS"))
    return bad


def proposed():
    return R.edited(R.read(R.LIB, "librarian.py"), PROPOSED)


def main(argv):
    now = {"tool": R.read(R.LIB, "approve.py"), "flow": R.read(R.ROOT, FLOW)}
    old = {"tool": before("library", "approve.py"), "flow": before(*FLOW.split(os.sep)), "librarian": before("library", "librarian.py")}
    if argv == ["--patch"]:
        a, b = R.read(R.LIB, "librarian.py").decode(), proposed().decode()
        print("".join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), "a/library/librarian.py", "b/library/librarian.py")), end="")
        return 0
    if argv == ["--note089"]:
        real, new = R.source, proposed()
        R.source = lambda *p: new if p == ("librarian.py",) and R.CODE is None else real(*p)
        return N.main([])
    if argv == ["--sabotage"]:
        now, new = old, old["librarian"]
    elif argv:
        print(__doc__)
        return 2
    else:
        new = proposed()
    held = {}
    print("P1 before the repair (%s)" % BASE)
    held["P1"] = not (l_all(old["tool"], L_TODAY) + w_all(old["flow"], dict.fromkeys(W_CASES, True)) + t_all(old["librarian"], T_TODAY))
    print("P2 one proposal")
    held["P2"] = not l_all(now["tool"], L_AFTER)
    print("P3 a second look before publishing")
    held["P3"] = not w_all(now["flow"], W_AFTER)
    print("P4 one title: the PROPOSED librarian, in force nowhere")
    held["P4"] = not t_all(new, T_AFTER)
    if not argv:
        print("planted defects")
        caught = {name: bad for name, bad in (
            ("the pointer is not compared", l_all(R.edited(now["tool"], [(POINTER, "if False:")]), L_AFTER, False)),
            ("the older line is not compared", l_all(R.edited(now["tool"], [(POINTER, POINTER[:-1] + ' and pid in read("policy_log.jsonl").decode().splitlines()[-1]:')]), L_AFTER, False)),
            ("the second look is not acted on", w_all(R.edited(now["flow"], [(ACT, "true")]), W_AFTER, False)))}
        for name, bad in caught.items():
            print("  %-34s %s" % (name, "caught by " + ", ".join(bad) if bad else "SURVIVED"))
        held["planted"] = all(caught.values())
    for k, v in held.items():
        print("%s %s" % (k, "HELD" if v else "REFUTED"))
    print("VERDICT %d of %d" % (sum(held.values()), len(held)))
    return 0 if all(held.values()) else 1


POINTER = 'if kept.get("proposal") != approved_name(c["body"]):'
ACT = 'test "$code" = 0'

if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    finally:
        shutil.rmtree(R.SCRATCH, ignore_errors=True)
