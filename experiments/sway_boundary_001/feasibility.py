#!/usr/bin/env python3
"""SWAY-BOUNDARY-001, feasibility counts only (C-FEAS). Reads this repository's history; tests no mechanism.

  python experiments/sway_boundary_001/feasibility.py      history of `main` at 7201267; needs a full clone (exit 2 if not)

For every results file it asks: which registration does it name, did that registration come first, and would a check that
watches the study's folder have raised an alarm over earlier outputs?
"""
import collections
import re
import subprocess
import sys

AT = "7201267efcd1d3b38bd524c350d7cd38a28bd211"
OUTPUT = re.compile(r"\.(txt|json|jsonl|csv|tsv|out|log|png|svg|npz|npy)$")


def git(*args, ok=True):
    r = subprocess.run(["git", *args], capture_output=True)
    if ok and r.returncode:
        print(f"COULD NOT RUN: git {' '.join(args[:2])}; a full clone is needed")
        sys.exit(2)
    return r


def out(*args):
    return git(*args).stdout.decode("utf-8", "replace")


added = {}  # path -> the first commit on main's history that added it
order = {}
for i, line in enumerate(out("log", AT, "--no-merges", "--diff-filter=A", "--name-only", "--format=@%H", "--reverse").split("\n")):
    if line.startswith("@"):
        cur = line[1:]
    elif line:
        added.setdefault(line, cur)


def before(a, b):
    """a is a proper ancestor of b"""
    return a != b and git("merge-base", "--is-ancestor", a, b, ok=False).returncode == 0


def registration(path, text):
    """The commit a results file names near the word 'registration', else the first commit of the registration it links."""
    m = re.search(r"(?is)regist(?:ration|ered).{0,300}?`([0-9a-f]{7,40})`", text)
    if m:
        r = git("rev-parse", "--verify", "-q", m.group(1) + "^{commit}", ok=False)
        if r.returncode == 0:
            return r.stdout.decode().strip(), "names the commit"
    folder = path.rsplit("/", 1)[0] + "/" if "/" in path else ""
    for link in re.findall(r"\]\(([^)#]*(?:PREREG|REGISTRATION)[^)#]*\.md)\)", text):
        parts = []
        for x in (folder + link).split("/"):
            if x == "..":
                parts = parts[:-1]
            elif x not in ("", "."):
                parts.append(x)
        if "/".join(parts) in added:
            return added["/".join(parts)], "links the file"
    return None, "names none"


tree = out("ls-tree", "-r", "--name-only", AT).split("\n")
results = [f for f in tree if re.search(r"RESULTS[^/]*\.md$", f)]
how, when = collections.Counter(), collections.Counter()
alarmed, watched, none, late = [], 0, [], []
for f in results:
    text = out("show", f"{AT}:{f}")
    reg, kind = registration(f, text)
    how[kind] += 1
    if reg is None:
        none.append(f)
        continue
    where = "same commit" if reg == added.get(f) else "before" if before(reg, added[f]) else "not before"
    when[where] += 1
    if where != "before":
        late.append(f"{f} ({where})")
    # the folder a path-level check would watch: the study's own, or results/<id>/
    if f.startswith("experiments/") and f.count("/") >= 2:
        folders = [f.rsplit("/", 1)[0] + "/"]
    else:
        key = re.sub(r"_?RESULTS.*$", "", f.rsplit("/", 1)[-1]).lower().replace("-", "_")
        folders = [d for d in {g.rsplit("/", 1)[0] + "/" for g in tree if g.startswith("results/")} if d.lower() == f"results/{key}/"]
    files = [g for g in tree if OUTPUT.search(g) and any(g.startswith(d) for d in folders)]
    if not files:
        continue
    watched += 1
    early = [g for g in files if g in added and before(added[g], reg)]
    if early:
        alarmed.append((f, len(early), len(files)))
print(f"results files on main at {AT[:7]}: {len(results)}; {dict(how)}")
print(f"the registration came before the results: {dict(when)}")
for x in late:
    print(f"   {x}")
print(f"studies with outputs in a folder of their own: {watched}; "
      f"with outputs there from before the registration (a folder-level check would alarm): {len(alarmed)}")
for f, n, m in alarmed:
    print(f"   {f}: {n} of {m} output files are older")
pre = [f for f in tree if re.search(r"(?i)prereg[^/]*\.md$", f)]
edited = [(f, out("log", AT, "--no-merges", "--format=%s", "--", f).strip().split("\n")[:-1]) for f in pre]
edited = [(f, s) for f, s in edited if s]
print(f"registration files: {len(pre)}; changed by a later commit: {len(edited)}")
for f, s in edited:
    amend = sum(bool(re.search(r"(?i)amendment|deviation|correction", x)) for x in s)
    print(f"   {f}: {len(s)} later commits, {amend} of them call themselves an amendment, deviation or correction")
print(f"results files that name no registration this script can find: {len(none)}")
for f in none:
    print(f"   {f}")
