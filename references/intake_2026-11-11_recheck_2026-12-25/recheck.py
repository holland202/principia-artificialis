#!/usr/bin/env python3
"""Post-merge re-check of references/intake_2026-11-11_prompt_injection_curation_aipoch.md (2026-12-25).

Why: the note cites live sources (a Hugging Face article and two GitHub repositories). CONTROLS.md C-EXT
("Live sources") asks for a re-fetch, with any change appended to the record as a dated update. This script
is that re-fetch, kept so anyone can run it again and get a dated answer.

What it does: fetches pinned commits of both repositories with git (depth 1, by SHA), fetches the article
page over HTTPS, and checks a fixed list of expectations: each claim present where the note says it is, each
superseded wording absent where it is gone, tags still pointing at their pinned commits, and no licence on any
surface of the code repository. It executes nothing it downloads; downloads go to a fresh temporary folder
that is deleted at the end.

Exploration disclosure (C-EXPLORE): these expectations were written after an exploratory check in the same
session. This is a record re-check (WORKFLOW.md W9), not a registered experiment, and it is self-tested: the
note and this script are both Claude's work (M10, C-INDEP).

Anti-vacuity (M3): two negative controls (a one-character change to a real quote) must be reported ABSENT on
every run. --sabotage flips one of them to "must be present"; the run must then exit 1.

Usage:
    python3 recheck.py              # exit 0 only if every expectation is met
    python3 recheck.py --sabotage   # must exit 1
Exit codes: 0 all met; 1 an expectation not met; 2 a source could not be fetched or read (UNKNOWN, not FAILED).
Needs git and network access to github.com and huggingface.co. Standard library only.
"""
import argparse
import datetime
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from html.parser import HTMLParser

AIPOCH = "https://github.com/aipoch/open-science"
JW = "https://github.com/JuneWayne/Verbalizing-LLMs-For-AI-Defense"
ARTICLE = "https://huggingface.co/blog/JuneWay128/actionable-interpretability-curating-effective-pro"

# Tag -> peeled commit, as pinned on 2026-12-25. Each pair is itself an expectation.
AIPOCH_TAGS = {
    "v1.0.6": "a6c6540c6d413d75ee8d651f2154b0b0aca87f00",
    "v1.2.1": "a18fd48055b0ef71afa15943244037f3509b881d",
    "v1.2.2": "dfb7b5923cbbb6294b1f775e51533afee209ccae",
    "v1.4.7": "e7efccfbd6b505a7d5da9d72d5d1f4ab685b644e",
}
JW_MAIN_PIN = "c9ecf76d500aa20528e924fdb3c064dac492f352"
JW_TAG, JW_TAG_PIN = "jlens-qwen25-7b-v1", "652cb25fd77a1e0eccda5dc68f23e1aa1b4b7dbe"
LICENCE_NAME = re.compile(r"(^|/)(licen[cs]e|copying|notice)(\.[^/]*)?$", re.I)

# (id, tag, path, needle, must_be_present)
AIPOCH_TEXT = [
    ("A01", "v1.0.6", "README.md", "replay checks do not establish scientific validity", True),
    ("A02", "v1.2.1", "README.md", "replay checks do not establish scientific validity", False),
    ("A03", "v1.2.1", "README.md", "36 of 37 test tasks correctly (97.30% task accuracy)", True),
    ("A04", "v1.2.1", "README.md", "The final tally includes retests.", True),
    ("A05", "v1.2.1", "README.md",
     "The November 6 tally includes retests and is not a first-pass success rate.", True),
    ("A06", "v1.2.1", "README.md", "DeepSeek Flash", True),
    ("A07", "v1.2.1", "README.md", "official programmatic scorer", True),
    ("A08", "v1.2.1", "README.md", "AstaBench", True),
    ("A09", "v1.2.1", "README.md", "ASI-Bench", True),
    ("A10", "v1.2.1", "README.md", "BiomniBench-DA", True),
    ("A11", "v1.2.1", "README.md", "CORE-Bench-Hard", True),
    ("A12", "v1.2.1", "README.md",
     "Received verification records describe the sender\u2019s checks, not a rerun on this computer.", True),
    ("A13", "v1.2.1", "docs/known-limitations.md",
     "Matching replay outputs does not establish sound methods or scientific validity", True),
    ("A14", "v1.2.1", "LICENSE", "Apache License", True),
    ("A15", "v1.2.1", "LICENSE", "Version 2.0, January 2004", True),
    ("A16", "v1.2.2", "README.md", "36 of 37 test tasks correctly (97.30% task accuracy)", False),
    ("A17", "v1.2.2", "README.md", "**36/37** tasks correct (97.30%, including retests)", True),
    ("A18", "v1.2.2", "README.md", "not a rerun on this computer", False),
    ("A19", "v1.2.2", "README.md", "They were not rerun for this release.", True),
    ("A20", "v1.4.7", "README.md", "**36/37** tasks correct (97.30%, including retests)", True),
    ("A21", "v1.4.7", "README.md", "Verification records describe the sender\u2019s checks.", True),
    ("A22", "v1.4.7", "README.md", "not a rerun on this computer", False),
    ("A23", "v1.4.7", "docs/known-limitations.md",
     "Matching replay outputs does not establish sound methods or scientific validity", True),
    ("A24", "v1.4.7", "LICENSE", "Apache License", True),
]
AIPOCH_NEG = ("ANC", "v1.2.1", "README.md", "36 of 38 test tasks correctly (97.30% task accuracy)", False)

# (id, path, needle, must_be_present) at JW_MAIN_PIN
JW_TEXT = [
    ("J05", "README.md", "8 ways of selecting training data from FIPI", True),
    ("J06", "README.md", "fine-tune Qwen2.5-7B-Instruct on 256 pairs", True),
    ("J07", "README.md",
     "I will not be open-sourcing the synthetic office prompt dataset due to privacy concerns", True),
    ("J08", "scripts/curation/configs/config_qwen7b.json", '"rank": 16', True),
    ("J09", "scripts/curation/configs/config_qwen7b.json", '"alpha": 32', True),
    ("J10", "scripts/curation/configs/config_qwen7b.json", '"selected_pairs": 256', True),
    ("J13", "README.md", "releases/download/jlens-qwen25-7b-v1/", True),
]

# (id, needle, must_be_present) in the article's visible text
ARTICLE_TEXT = [
    ("H03", 'Actionable Interpretability: Curating Effective Prompt Injection "Exams" for Fine-Tuning SLMs', True),
    ("H04", "Ethan Cao", True),
    ("H05", "Rank 16", True),
    ("H06", "alpha 32", True),
    ("H07", "Qwen2.5-7B-Instruct", True),
    ("H08", "Each of the 8 curation methods selects 256 training pairs from FIPI", True),
    ("H09", "Random Selection", True),
    ("H10", "Text Diversity Selection: Using TF-IDF", True),
    ("H11", "Model Failed Instances Selection", True),
    ("H12", "Logistic Regression", True),
    ("H13", "Linear SVM", True),
    ("H14", "Two layer neural network", True),
    ("H15", "J-Lens (Fitted on LLMail-Inject)", True),
    ("H16", "J-Lens (Fitted on Synthetic Email Prompts)", True),
    ("H17", "least attack success rate across 6 benchmarks", True),
    ("H18", "based classifiers' selected training data achieved the lowest Attack Success Rate", True),
    ("H19", "The three trained probes achieved much better testing classification accuracy", True),
    ("H20", "J-Lens based classifiers performed significantly worse", True),
    ("H21", "across the other benchmarks (apart from InjecAgent)", True),
    ("H22", "lower ASR does not equate to 100% task completion", True),
    ("H23", "I tested the models on safe prompts to examine task completion rate", True),
    ("H24", "repeating a single token until it reached its length limit", True),
    ("H25", "although one is FIPI's unseen data itself", True),
    ("H26", "I will not be open-sourcing the full synthetic dataset due to concerns for privacy", True),
]
ARTICLE_NEG = ("HNC", "lower ASR does not equate to 99% task completion", False)


class Unknown(Exception):
    """A source could not be fetched or read: the outcome is UNKNOWN, never FAILED or SAFE."""


def git(*args, cwd=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    cmd = ["git"] + (["-C", cwd] if cwd else []) + list(args)
    try:
        r = subprocess.run(cmd, env=env, capture_output=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Unknown(f"git {' '.join(args[:2])}: {e}")
    return r.returncode, r.stdout, r.stderr.decode("utf-8", "replace").strip()


def peeled_tags(url):
    rc, out, err = git("ls-remote", "--tags", url)
    if rc != 0:
        raise Unknown(f"ls-remote {url}: {err[:200]}")
    tags = {}
    for line in out.decode().splitlines():
        sha, ref = line.split("\t")
        name = ref[len("refs/tags/"):]
        if name.endswith("^{}"):
            tags[name[:-3]] = sha          # annotated: the peeled commit wins
        else:
            tags.setdefault(name, sha)     # lightweight: the ref is the commit
    return tags


def remote_head(url, ref="HEAD"):
    rc, out, err = git("ls-remote", url, ref)
    if rc != 0 or not out:
        raise Unknown(f"ls-remote {url} {ref}: {err[:200]}")
    return out.decode().split("\t")[0]


def fetch(workdir, url, sha):
    if not os.path.isdir(os.path.join(workdir, ".git")):
        os.makedirs(workdir, exist_ok=True)
        git("init", "-q", cwd=workdir)
        git("remote", "add", "origin", url, cwd=workdir)
    rc, _, err = git("fetch", "-q", "--depth", "1", "origin", sha, cwd=workdir)
    if rc != 0:
        raise Unknown(f"fetch {url} {sha[:7]}: {err[:200]}")


def show(workdir, sha, path):
    rc, out, err = git("show", f"{sha}:{path}", cwd=workdir)
    if rc != 0:
        raise Unknown(f"read {sha[:7]}:{path}: {err[:200]}")
    return out.decode("utf-8", "replace")


def files(workdir, sha):
    rc, out, err = git("ls-tree", "-r", "--name-only", sha, cwd=workdir)
    if rc != 0:
        raise Unknown(f"ls-tree {sha[:7]}: {err[:200]}")
    return out.decode().splitlines()


def loose(s):
    return (s.replace("\u2019", "'").replace("\u2018", "'")
             .replace("\u201c", '"').replace("\u201d", '"'))


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def page_text(raw):
    p = _Text()
    p.feed(raw)
    return re.sub(r"\s+", " ", " ".join(p.parts))


results = []  # (id, met, line)


def record(cid, met, detail):
    results.append((cid, met, f"[{'OK  ' if met else 'MISS'}] {cid}  {detail}"))


def expect_text(cid, haystack, needle, must, where):
    exact, approx = haystack.count(needle), loose(haystack).count(loose(needle))
    found = approx > 0
    record(cid, found == must,
           f"{where}  expect={'present' if must else 'absent '}  found={approx}"
           f"{'' if exact == approx else f' (exact {exact})'}  {needle!r}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sabotage", action="store_true", help="flip one negative control; the run must exit 1")
    args = ap.parse_args()
    neg_a = AIPOCH_NEG[:4] + (True,) if args.sabotage else AIPOCH_NEG
    # AIPOCH: tag pins + text + ANC | JW: J01-J04 + text + J11-J12 | article: H01, H02, H27, H28 + text + HNC
    expected_total = (len(AIPOCH_TAGS) + len(AIPOCH_TEXT) + 1 + 4 + len(JW_TEXT) + 2
                      + 4 + len(ARTICLE_TEXT) + 1)

    print(f"recheck of the 2026-11-11 intake note | run {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%M:%SZ}"
          f" | python {sys.version.split()[0]}{' | SABOTAGE: ANC must be present' if args.sabotage else ''}")
    tmp = tempfile.mkdtemp(prefix="pa_recheck_")
    try:
        # --- AIPOCH: tag pins, then text at each pinned commit
        tags = peeled_tags(AIPOCH)
        newest = sorted((t for t in tags if re.fullmatch(r"v\d+\.\d+\.\d+", t)),
                        key=lambda t: tuple(int(x) for x in t[1:].split(".")))[-1]
        print(f"info  AIPOCH HEAD {remote_head(AIPOCH)[:7]}; newest release tag {newest} -> {tags[newest][:7]}")
        a_dir = os.path.join(tmp, "aipoch")
        for tag, pin in AIPOCH_TAGS.items():
            record(f"T-{tag}", tags.get(tag) == pin,
                   f"AIPOCH tag {tag} -> {str(tags.get(tag))[:7]}  pinned {pin[:7]}")
            fetch(a_dir, AIPOCH, pin)
        for cid, tag, path, needle, must in AIPOCH_TEXT + [neg_a]:
            expect_text(cid, show(a_dir, AIPOCH_TAGS[tag], path), needle, must, f"AIPOCH {tag}:{path}")

        # --- Code repository of Item 1: pinned main and the weights tag
        j_dir = os.path.join(tmp, "jw")
        now_main = remote_head(JW, "refs/heads/main")
        print(f"info  JuneWayne main now {now_main[:7]} ({'unchanged since' if now_main == JW_MAIN_PIN else 'MOVED from'} pin {JW_MAIN_PIN[:7]})")
        fetch(j_dir, JW, JW_MAIN_PIN)
        tree = files(j_dir, JW_MAIN_PIN)
        lic = [f for f in tree if LICENCE_NAME.search(f)]
        record("J01", not lic, f"JW {JW_MAIN_PIN[:7]}: no LICENSE/LICENCE/COPYING/NOTICE file among {len(tree)} files  found={lic}")
        expect_text("J02", show(j_dir, JW_MAIN_PIN, "README.md").lower(), "licen", False, f"JW {JW_MAIN_PIN[:7]}:README.md")
        expect_text("J03", show(j_dir, JW_MAIN_PIN, "pyproject.toml").lower(), "licen", False, f"JW {JW_MAIN_PIN[:7]}:pyproject.toml")
        rc, out, err = git("grep", "-I", "-i", "-l", "-e", "SPDX-License-Identifier", JW_MAIN_PIN, "--", cwd=j_dir)
        if rc not in (0, 1):
            raise Unknown(f"git grep: {err[:200]}")
        record("J04", rc == 1, f"JW {JW_MAIN_PIN[:7]}: no SPDX-License-Identifier in any file  hits={out.decode().split()}")
        for cid, path, needle, must in JW_TEXT:
            expect_text(cid, show(j_dir, JW_MAIN_PIN, path), needle, must, f"JW {JW_MAIN_PIN[:7]}:{path}")
        jw_tags = peeled_tags(JW)
        record("J11", jw_tags.get(JW_TAG) == JW_TAG_PIN,
               f"JW tag {JW_TAG} -> {str(jw_tags.get(JW_TAG))[:7]}  pinned {JW_TAG_PIN[:7]}")
        fetch(j_dir, JW, JW_TAG_PIN)
        tag_lic = [f for f in files(j_dir, JW_TAG_PIN) if LICENCE_NAME.search(f)]
        record("J12", not tag_lic, f"JW {JW_TAG_PIN[:7]} (tag {JW_TAG}): no licence-named file  found={tag_lic}")

        # --- The article (a live page)
        req = urllib.request.Request(ARTICLE, headers={
            "User-Agent": "principia-artificialis-recheck/1.0 (+https://github.com/holland202/principia-artificialis)"})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                status, body = r.status, r.read()
        except Exception as e:  # network, TLS or HTTP error: the outcome is unknown
            raise Unknown(f"article fetch: {e}")
        raw = body.decode("utf-8", "replace")
        pub = re.search(r'"datePublished":\s*"([^"]+)"', raw)
        mod = re.search(r'"dateModified":\s*"([^"]+)"', raw)
        print(f"info  article: HTTP {status}, {len(body)} bytes, sha256 {hashlib.sha256(body).hexdigest()[:16]}…"
              f" (varies per fetch), datePublished {pub.group(1) if pub else None}, dateModified {mod.group(1) if mod else None}")
        record("H01", status == 200, f"article HTTP status {status}")
        record("H02", bool(pub) and pub.group(1).startswith("2026-11-09"),
               f"article datePublished {pub.group(1) if pub else None} starts 2026-11-09")
        text = page_text(raw)
        for cid, needle, must in ARTICLE_TEXT + [ARTICLE_NEG]:
            expect_text(cid, text, needle, must, "article text")
        expect_text("H27", raw, "github.com/JuneWayne/Verbalizing-LLMs-For-AI-Defense", True, "article html")
        expect_text("H28", text.lower(), "licen", False, "article text")
    except Unknown as e:
        for _, _, line in results:
            print(line)
        print(f"UNKNOWN: {e}\nNOT RUN / BLOCKED after {len(results)} of {expected_total} expectations; exit 2")
        return 2
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    for _, _, line in results:
        print(line)
    met = sum(1 for _, ok, _ in results if ok)
    if len(results) != expected_total:  # fail closed if any expectation was skipped or added silently
        print(f"COUNT MISMATCH: evaluated {len(results)}, registered {expected_total}; exit 2")
        return 2
    verdict = 0 if met == expected_total else 1
    print(f"{met}/{expected_total} expectations met; exit {verdict}")
    return verdict


if __name__ == "__main__":
    sys.exit(main())
