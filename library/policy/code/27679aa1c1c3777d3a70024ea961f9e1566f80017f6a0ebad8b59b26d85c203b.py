#!/usr/bin/env python3
"""librarian.py — the Veritas Library's librarian (Principia Artificialis note082).

Nothing gets on a shelf without a check that is shown, at admission, to be able
to fail. Standard library only; runs in Termux, CI and the container.

  python library/librarian.py crawl [estate|arxiv|hf|all]   candidates -> QUARANTINE
  python library/librarian.py admit                          run every quarantined check
  python library/librarian.py recheck                        re-run checks on admitted entries
  python library/librarian.py fold                           rebuild catalog.json from the ledger
  python library/librarian.py query WORDS...                 search the catalogue (for agents and people)
  python library/librarian.py ingest FILE.json --by NAME     a contributor's candidates -> QUARANTINE
  python library/librarian.py selftest                       the verdict parser's registered cases

admit and recheck need an approved rule in force (note088). Without one they print "NOTHING DECIDED: <reason>", write
nothing and exit 3. Each decision names the rule, the policy log as it stood, and the stored observation it rests on.

Design (registered in research_notes/note082_veritas_library.md):
  * The ledger (library/ledger.jsonl) is append-only. The catalogue is a fold of it.
  * Check outcomes: PASS, FAIL (source reached and disagrees), UNREACHABLE (could not look).
    UNREACHABLE never becomes PASS or FAIL. RENAMED (note089): a paper's newest title differs, an older one fits.
  * Negative twin: at admission each check is judged again with its expected value
    altered. Admitted only if the real check PASSES and the twin FAILS; otherwise VACUOUS.
  * Freshness is separate from truth: f = 0.5 ** (days since last PASS / half-life).

Provenance: Claude (Anthropic, Opus 5.5) at Chad Edward Holland's direction,
2026-12-04 -> human validation: not performed -> human responsibility: Chad
Edward Holland. Self-tested only.
"""

import datetime as _dt
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
LEDGER = os.path.join(HERE, "ledger.jsonl")
CATALOG = os.path.join(HERE, "catalog.json")
VERSION = "librarian 1.15"
MUTABLE = os.path.join(HERE, "mutable.json")
CONTRACT = os.path.join(HERE, "examiner_contract.json")  # librarian 1.14: names the policy log and the stores

HALF_LIFE_DAYS = {"reproduce": 30.0, "file_contains": 30.0, "api_field": 90.0}
CHECK_TYPES = ("reproduce", "file_contains", "api_field", "exists")
KINDS = ("paper", "model", "dataset", "note", "finding", "fact", "reference")  # shelves in library.html
TWIN_SUFFIX = " ≠"
UA = "VeritasLibrary/1.0 (Principia Artificialis note082; https://github.com/holland202/principia-artificialis)"
REPRODUCE_TIMEOUT = 900
FETCH_TIMEOUT = 30
MAX_EVIDENCE = 5000000  # bytes of one stored observation (note088 K1.6)


# --------------------------------------------------------------------------
# time and ids
# --------------------------------------------------------------------------

def utc_now():
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    return _dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=_dt.timezone.utc)


def entry_id(kind, ref, claim):
    return hashlib.sha256(json.dumps([kind, ref, claim]).encode()).hexdigest()[:12]


def norm(s):
    return " ".join(str(s).split())


# --------------------------------------------------------------------------
# observing a source (the only part that touches the world)
# --------------------------------------------------------------------------

class Observer:
    """Fetches raw material for checks. In replay mode it reads recorded observations."""

    def __init__(self, repo=REPO, replay=None, record=None):
        self.repo = repo
        self.replay = replay            # dict key -> observation, or None for live
        self.record = record            # dict to fill with observations, or None
        self._cache = {}
        self._tracked = None
        self._last_arxiv = 0.0

    @staticmethod
    def key(check):
        t = check["type"]
        if t == "reproduce":
            return "reproduce:" + json.dumps(check["cmd"])
        if t == "file_contains":
            return "file:" + check["path"]
        return t + ":" + check.get("url", "")

    @staticmethod
    def slot(check):
        """What one answer is good for. A web page answers differently for each field (note088 K1.1)."""
        return Observer.key(check), check.get("format", "json"), check.get("field")

    def observe(self, check):
        k, slot = self.key(check), self.slot(check)
        if slot in self._cache:
            return self._cache[slot]
        if self.replay is not None:
            obs = self.replay.get(k, {"unreachable": "not in the replay record"})
        else:
            obs = self._live(check)
        self._cache[slot] = obs
        if self.record is not None:
            self.record[k] = obs
        return obs

    def _ours(self, path):
        """(the file's real path or None, is there nothing at this place in the repository). Only a file that git tracks here
        counts, links followed: what is read or run is published as evidence (note088 K1.2, K1.3)."""
        if self._tracked is None:
            p = subprocess.run(["git", "ls-files", "-z"], cwd=self.repo, capture_output=True)
            self._tracked = set(os.fsdecode(p.stdout).split("\0")) if p.returncode == 0 else set()
        real, root = os.path.realpath(os.path.join(self.repo, path)), os.path.realpath(self.repo)
        inside = os.path.commonpath([real, root]) == root
        return real if inside and os.path.relpath(real, root) in self._tracked else None, inside and not os.path.lexists(real)

    def _live(self, check):
        t = check["type"]
        try:
            if t == "reproduce":
                cmd = list(check["cmd"])
                if len(cmd) < 2 or not os.path.basename(cmd[0]).startswith("python") or self._ours(cmd[1])[0] is None or \
                        cmd[1:] != ci_cmd(cmd[1])[1:]:  # no arguments of a candidate's own choice (K4)
                    return {"unreachable": "only a Python script that git tracks here is run, the way the crawler runs it"}
                cmd[0] = sys.executable  # Amendment 1: run with this interpreter
                p = subprocess.run(cmd, cwd=self.repo, capture_output=True, text=True,
                                   timeout=REPRODUCE_TIMEOUT)
                lines = [ln.strip() for ln in p.stdout.splitlines() if ln.strip()]
                return {"rc": p.returncode, "lines": lines}
            if t == "file_contains":
                path, nothing = self._ours(check["path"])
                if path is None and not nothing:
                    return {"unreachable": "only a file that git tracks here is read"}
                if path is None or not os.path.isfile(path):
                    return {"missing": True}
                with open(path, encoding="utf-8", errors="replace") as f:
                    return {"text": f.read()}
            if t in ("api_field", "exists"):
                return self._fetch(check)
        except subprocess.TimeoutExpired:
            return {"unreachable": "timeout after %d s" % REPRODUCE_TIMEOUT}
        except Exception as e:  # fail closed: could not look
            return {"unreachable": "%s: %s" % (type(e).__name__, str(e)[:160])}
        return {"unreachable": "unknown check type"}

    def _ask(self, url):
        """(status, body), or the observation that says why there is none."""
        if "arxiv.org" in url:  # arXiv asks for no more than one request every 3 seconds
            wait = 3.1 - (time.time() - self._last_arxiv)
            if wait > 0:
                time.sleep(wait)
            self._last_arxiv = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return {"status": e.code}
            return {"unreachable": "HTTP %d" % e.code}
        except Exception as e:
            return {"unreachable": "%s: %s" % (type(e).__name__, str(e)[:160])}

    def _fetch(self, check):
        got, paper = self._ask(check["url"]), paper_of(check)
        if isinstance(got, dict):  # for an unknown paper arXiv has an empty page, not a 404 (note089 K2.1)
            return {"unreachable": "HTTP %d" % got["status"]} if paper and "status" in got else got
        status, raw = got
        obs = {"status": status, "sha256": hashlib.sha256(raw).hexdigest()}
        if paper:
            return self._versions(paper, raw, obs)
        if check["type"] == "api_field":
            try:
                obs["value"] = extract(raw, check.get("format", "json"), check["field"])
            except Exception as e:
                obs["value"] = None
                obs["parse_error"] = "%s: %s" % (type(e).__name__, str(e)[:120])
        return obs

    def _versions(self, paper, raw, obs):
        """note089 D1: the newest title and, in order, the title of every version before it. Anything less is "could not look"."""
        new, older = titles(raw), []
        m = re.fullmatch(re.escape(paper) + r"v([1-9]\d*)", " ".join(new))
        if not m:  # nothing, something else, or more than one thing
            return {"unreachable": "arXiv's answer is not about this paper"}
        n = int(m.group(1))
        if n > 1:
            ids = ["%sv%d" % (paper, k) for k in range(1, n)]
            got = self._ask("https://export.arxiv.org/api/query?max_results=%d&id_list=%s" % (n, ",".join(ids)))
            if isinstance(got, dict):
                return {"unreachable": "older versions: %s" % (got.get("unreachable") or "HTTP %d" % got["status"])}
            held = titles(got[1])
            if set(held) != set(ids):
                return {"unreachable": "arXiv's answer misses an older version"}
            older, raw = [held[i] for i in ids], raw + got[1]
        return dict(obs, sha256=hashlib.sha256(raw).hexdigest(), value=new[m.group(0)], version=n, older=older)


ATOM = "{http://www.w3.org/2005/Atom}"
PAPER = re.compile(r"https://export\.arxiv\.org/api/query\?id_list=([^,&\s]+)")


def paper_of(check):
    """The arXiv id whose newest title a check asks for, or None (note089)."""
    if (check.get("type"), check.get("format"), check.get("field")) != ("api_field", "atom", "entry/title"):
        return None
    m = PAPER.fullmatch(check["url"])
    return m.group(1) if m and not re.search(r"v\d+$", m.group(1)) else None


def titles(raw):
    """arXiv's answer as {id with its version: title}. A version without a plain title, or listed twice, is an error."""
    out = {}
    for e in ET.fromstring(raw).findall(ATOM + "entry"):
        name, title = e.find(ATOM + "id").text.strip().rsplit("/abs/", 1)[-1], e.find(ATOM + "title")
        if not _text(title.text) or len(title) or name in out:  # len: markup inside, of which .text is only the start (note089 K3.3)
            raise ValueError("arXiv's answer has no plain title for %s, or two" % name)
        out[name] = norm(title.text)
    return out


def extract(raw, fmt, field):
    """Read one field. JSON: dotted path. Atom: 'entry/title' style path (first match)."""
    if fmt == "atom":
        node = ET.fromstring(raw)
        for part in field.split("/"):
            node = node.find(ATOM + part) if node is not None else None
        return norm(node.text) if node is not None and node.text else None
    data = json.loads(raw)
    for part in field.split("."):
        if isinstance(data, dict):
            data = data.get(part)
        else:
            return None
    return data


# --------------------------------------------------------------------------
# judging (pure; no I/O)
# --------------------------------------------------------------------------

def expected_of(check):
    return {"reproduce": "expect_line", "file_contains": "text", "api_field": "equals"}.get(check["type"])


def judge(check, obs, expected):
    """PASS / RENAMED / FAIL / UNREACHABLE for one observation and one expected value."""
    if "unreachable" in obs:
        return "UNREACHABLE"
    t = check["type"]
    if t == "reproduce":
        return "PASS" if obs.get("rc") == 0 and str(expected).strip() in obs.get("lines", []) else "FAIL"
    if t == "file_contains":
        return "PASS" if "text" in obs and expected in obs["text"] else "FAIL"
    if t == "api_field":
        if obs.get("status") in (404, 410):
            return "FAIL"
        v = obs.get("value")
        if isinstance(v, list):
            return "PASS" if expected in v else "FAIL"
        if v is not None and norm(v) == norm(expected):
            return "PASS"
        return "RENAMED" if any(norm(t) == norm(expected) for t in obs.get("older", ())) else "FAIL"  # note089 D2
    return "FAIL"


_DIGITS = re.compile(r"\d+")


def _masked_finding(line):
    """(prediction id, verdict word, rest with digit runs masked) or None. Amendment 6's rule."""
    m = FINDING.match(line)
    if not m:
        return None
    return (m.group(1), m.group(2), _DIGITS.sub("#", line[m.end():].strip()))


def drift_class(kind, expected, obs):
    """Librarian 1.9 (note082 Amendment 7), the rule registered in Amendment 6, unchanged: PASS / DRIFTED /
    FAILED / UNREACHABLE. DRIFTED: a finding whose script exits 0 and still prints the same prediction id and
    verdict word, with only digits after the verdict word changed. Facts are never DRIFTED."""
    if "unreachable" in obs:
        return "UNREACHABLE"
    if judge({"type": "reproduce"}, obs, expected) == "PASS":
        return "PASS"
    if kind != "finding" or obs.get("rc") != 0:
        return "FAILED"
    want = _masked_finding(str(expected).strip())
    if want is None:
        return "FAILED"
    return "DRIFTED" if any(_masked_finding(ln) == want for ln in obs.get("lines", [])) else "FAILED"


def finding_key(e, source=False):
    """Librarian 1.9: (cmd, prediction id) for an admitted `reproduce` finding, else None.
    Librarian 1.11 (note082 Amendment 9): source=True adds (source.ref, source.url), so entries from different
    sources never share a lineage."""
    chk = e.get("check", {})
    if e.get("kind") != "finding" or chk.get("type") != "reproduce":
        return None
    m = FINDING.match(str(chk.get("expect_line", "")))
    if not m:
        return None
    if source:
        src = e.get("source") or {}
        return (json.dumps(chk.get("cmd")), m.group(1), json.dumps([src.get("ref"), src.get("url")]))
    return (json.dumps(chk.get("cmd")), m.group(1))


_DECLARED = re.compile(r"(\d+(?:\.\d+)?)(\s+)([A-Za-z]+)")


def load_mutable(path=None):
    """Librarian 1.10 (note082 Amendment 8): declared mutable fields, {"scripts/x.py P2": [{"unit", "min"}]}."""
    path = path or MUTABLE
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _script_of(cmd):
    for part in cmd or []:
        if str(part).endswith(".py"):
            return str(part)
    return json.dumps(cmd)


def declared_fields(cmd, pid, mutable):
    return {f["unit"]: f.get("min") for f in mutable.get("%s %s" % (_script_of(cmd), pid), [])}


def _declared_mask(line, fields):
    """(prediction id, verdict word, rest with declared digit runs masked, [(unit, value)]) or None."""
    m = FINDING.match(line)
    if not m:
        return None
    vals = []

    def sub(mm):
        if mm.group(3) in fields:
            vals.append((mm.group(3), float(mm.group(1))))
            return "#" + mm.group(2) + mm.group(3)
        return mm.group(0)
    return (m.group(1), m.group(2), _DECLARED.sub(sub, line[m.end():].strip()), vals)


def _within(vals, fields):
    return all(fields.get(u) is None or v >= fields[u] for u, v in vals)


def guard_class(kind, cmd, expected, obs, mutable):
    """Librarian 1.10 (note082 Amendment 8): PASS / DRIFTED / REVIEW_REQUIRED / FAILED / UNREACHABLE.
    DRIFTED only when exactly one printed line keeps the prediction id and verdict word and differs from the
    expected line only in declared mutable fields, each at or above its minimum. Fail closed otherwise."""
    if "unreachable" in obs:
        return "UNREACHABLE"
    if judge({"type": "reproduce"}, obs, expected) == "PASS":
        return "PASS"
    if kind != "finding" or obs.get("rc") != 0:
        return "FAILED"
    m = FINDING.match(str(expected).strip())
    if not m:
        return "FAILED"
    fields = declared_fields(cmd, m.group(1), mutable)
    want = _declared_mask(str(expected).strip(), fields)
    cands = [ln for ln in obs.get("lines", [])
             if FINDING.match(ln) and FINDING.match(ln).group(1) == m.group(1) and FINDING.match(ln).group(2) == m.group(2)]
    if not cands:
        return "FAILED"
    ok = [ln for ln in cands if _declared_mask(ln, fields)[:3] == want[:3] and _within(_declared_mask(ln, fields)[3], fields)]
    return "DRIFTED" if len(cands) == 1 and len(ok) == 1 else "REVIEW_REQUIRED"


def equivalent(cmd, old_line, new_line, mutable):
    """Librarian 1.10: may the new finding line supersede the old one? Same id and verdict word, equal after
    masking declared fields only, new declared values at or above their minimums."""
    m = FINDING.match(str(old_line))
    if not m:
        return False
    fields = declared_fields(cmd, m.group(1), mutable)
    a, b = _declared_mask(str(old_line), fields), _declared_mask(str(new_line), fields)
    return bool(a and b) and a[:3] == b[:3] and _within(b[3], fields)


# Librarian 1.11 (note082 Amendment 9): typed, positioned declared fields. An unsigned integer preceded by the
# start of the text, whitespace, "(" or "[", then whitespace and a unit word. Anything else is compared literally.
# Amendment 9 W5 attack (self-tested): ASCII digits only, at most 18 of them, so a Unicode digit is compared
# literally and a 4,301-digit run cannot make int() raise (the build as first run used \d+ and crashed on it).
_TYPED = re.compile(r"(?<![^\s(\[])([0-9]{1,18})(?![0-9])(\s+)([A-Za-z]+)\b")


def same_id_lines(obs, pid):
    """Printed lines whose FINDING prediction id is pid, whatever their verdict word."""
    out = []
    for ln in obs.get("lines", []) or []:
        mm = FINDING.match(str(ln))
        if mm and mm.group(1) == pid:
            out.append(str(ln))
    return out


def declared_spec(cmd, pid, mutable):
    """{(unit, at): min} for this script and prediction id (librarian 1.11; `at` defaults to 0)."""
    spec = {}
    for f in mutable.get("%s %s" % (_script_of(cmd), pid), []):
        spec[(f["unit"], int(f.get("at", 0)))] = f.get("min")
    return spec


def _typed_mask(line, spec):
    """(prediction id, verdict word, rest with only the declared occurrences masked, [(unit, at, int value)])."""
    m = FINDING.match(line)
    if not m:
        return None
    rest = line[m.end():].strip()
    seen, vals = {}, []

    def sub(mm):
        unit = mm.group(3)
        at = seen.get(unit, 0)
        seen[unit] = at + 1
        if (unit, at) in spec:
            vals.append((unit, at, int(mm.group(1))))
            return "#" + mm.group(2) + unit
        return mm.group(0)
    return (m.group(1), m.group(2), _TYPED.sub(sub, rest), vals)


def _typed_within(vals, spec):
    seen = {(u, a) for u, a, _ in vals}
    if seen != set(spec):  # every declared field must be present exactly where it was declared
        return False
    return all(spec[(u, a)] is None or v >= spec[(u, a)] for u, a, v in vals)


def strict_class(kind, cmd, expected, obs, mutable):
    """Librarian 1.11 (note082 Amendment 9): PASS / DRIFTED / REVIEW_REQUIRED / FAILED / UNREACHABLE.
    For a finding: more than one printed line with the expected prediction id is REVIEW_REQUIRED before any
    exact match is looked at; DRIFTED needs exactly one such line, with the same verdict word, equal to the
    expected line after masking only the declared, positioned, unsigned-integer fields, each at or above its
    minimum. Anything else that is not an exact single match is REVIEW_REQUIRED or FAILED. Fail closed."""
    if "unreachable" in obs:
        return "UNREACHABLE"
    exp = str(expected).strip()
    m = FINDING.match(exp)
    if kind != "finding" or not m:
        if judge({"type": "reproduce"}, obs, expected) == "PASS":
            return "PASS"
        return "FAILED"
    if obs.get("rc") != 0:
        return "FAILED"
    same = same_id_lines(obs, m.group(1))
    if len(same) > 1:
        return "REVIEW_REQUIRED"
    if not same:
        return "FAILED"
    if judge({"type": "reproduce"}, obs, expected) == "PASS":
        return "PASS"
    line = same[0].strip()
    if FINDING.match(line).group(2) != m.group(2):
        return "FAILED"
    spec = declared_spec(cmd, m.group(1), mutable)
    if not spec:
        return "REVIEW_REQUIRED"
    want, got = _typed_mask(exp, spec), _typed_mask(line, spec)
    if want[:3] == got[:3] and _typed_within(want[3], spec) and _typed_within(got[3], spec):
        return "DRIFTED"
    return "REVIEW_REQUIRED"


def strict_equivalent(cmd, old_line, new_line, mutable):
    """Librarian 1.11: may the new line supersede the old one? Same id and verdict word, equal after masking the
    declared, positioned, unsigned-integer fields only, every declared field present, new values at or above
    their minimums."""
    m = FINDING.match(str(old_line))
    if not m:
        return False
    spec = declared_spec(cmd, m.group(1), mutable)
    a, b = _typed_mask(str(old_line).strip(), spec), _typed_mask(str(new_line).strip(), spec)
    if not (a and b) or a[:3] != b[:3]:
        return False
    if str(old_line).strip() == str(new_line).strip():
        return True
    return bool(spec) and _typed_within(a[3], spec) and _typed_within(b[3], spec)


def vacuity_reason(check):
    t = check.get("type")
    if t not in CHECK_TYPES:
        return "unknown check type %r" % t
    if t == "exists":
        return "an existence check cannot tell a true claim from a false one about the same object"
    exp = check.get(expected_of(check), "")
    if not str(exp).strip():
        return "the expected value is empty, so the check cannot fail on the claim"
    return None


def admission(check, observer, sabotage=False, kind=None, strict=False):
    """Run one check with its negative twin. Returns (decision, outcome, twin_outcome, note).
    Librarian 1.11: with strict=True, a passing finding whose observation prints its prediction id more than
    once is not admitted: the decision is REVIEW (needs a person)."""
    if sabotage:  # the gate switched off: no vacuity rule, no twin, every check passes
        return "ADMIT", "PASS", None, "sabotage: gate disabled"
    why = vacuity_reason(check)
    if why:
        return "REJECT_VACUOUS", None, None, why
    obs = observer.observe(check)
    exp = str(check[expected_of(check)])
    outcome = judge(check, obs, exp)
    if outcome == "UNREACHABLE":
        return "UNREACHABLE", outcome, None, obs.get("unreachable", "")
    twin = judge(check, obs, exp + TWIN_SUFFIX)
    if outcome in ("FAIL", "RENAMED"):  # at the door an outdated title is a wrong one (note089 D3)
        return "REJECT_CHECK_FAILED", outcome, twin, ""
    if twin != "FAIL":
        return "REJECT_VACUOUS", outcome, twin, "the negative twin also passed"
    if strict and kind == "finding" and check.get("type") == "reproduce":
        m = FINDING.match(exp.strip())
        if m and len(same_id_lines(obs, m.group(1))) != 1:
            return "REVIEW", outcome, twin, "more than one printed line has prediction id %s" % m.group(1)
    return "ADMIT", outcome, twin, ""


# --------------------------------------------------------------------------
# ledger and fold
# --------------------------------------------------------------------------

def read_ledger(path=LEDGER):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def put(path, data, mode="wb"):
    """Every byte of evidence and ledger goes through here, in one write per file."""
    with open(path, mode, buffering=0) as f:
        if f.write(data) != len(data):
            raise OSError("%s: not all bytes were written" % path)


def append(events, path=LEDGER):
    if events:
        put(path, "".join(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n" for e in events).encode("utf-8"), "ab")


def freshness(last_pass, half_life, now):
    if not last_pass:
        return 0.0
    days = (now - parse_iso(last_pass)).total_seconds() / 86400.0
    return 0.5 ** (max(days, 0.0) / half_life)


def state_of(e, now, durable=True):
    if e.get("superseded_by"):
        return "SUPERSEDED"
    if e["decision"] in ("REJECT_VACUOUS", "REJECT_CHECK_FAILED", "REJECT_RESOLVED"):
        return "REJECTED"
    if e.get("held") and (durable or e.get("admitted_at")):  # 1.12: held until a RESOLVE; 1.13 (C4): quarantined too
        return "REVIEW_REQUIRED"
    if e["decision"] in ("QUARANTINE", "UNREACHABLE") and not e.get("admitted_at"):
        return "UNREACHABLE" if e["decision"] == "UNREACHABLE" else "QUARANTINE"
    last = e.get("last_outcome")
    if last == "FAIL":
        return "FAILED"
    if last == "RENAMED":  # librarian 1.15 (note089 D4): on the shelf, but not a passing check
        return "RENAMED"
    if last == "DRIFT":  # librarian 1.9: re-checked, same verdict, numbers moved
        return "DRIFTED"
    if last == "REVIEW":  # librarian 1.10: same verdict, but a change the guard cannot clear
        return "REVIEW_REQUIRED"
    if last == "UNREACHABLE":
        return "UNREACHABLE"
    f = freshness(e.get("last_pass_at"), e["half_life_days"], now)
    if f > 0.5:
        return "FRESH"
    if f > 0.25:
        return "AGING"
    return "STALE"


def fold(events, now, repeat_admit_resets=False, durable=True):
    """The catalogue is a pure function of the ledger and a clock.

    Librarian 1.8 (note082 Amendment 5): an ADMIT on an entry that is already admitted is kept in its
    history as a REPEAT and changes nothing else, so a forked run cannot hide a CHECK FAIL recorded
    between two admissions. repeat_admit_resets=True restores the 1.7 rule, for the A5 sabotage arm only.
    """
    entries = {}
    for idx, ev in enumerate(events):
        k, eid = ev["event"], ev["id"]
        if k == "QUARANTINE":
            if eid not in entries:
                e = dict(ev["entry"])
                e.update(id=eid, decision="QUARANTINE", quarantined_at=ev["at"], history=[],
                         half_life_days=HALF_LIFE_DAYS.get(e["check"]["type"], 30.0))
                entries[eid] = e
            continue
        e = entries.get(eid)
        if e is None:
            continue
        if k == "ADMIT":
            if e.get("admitted_at") and not repeat_admit_resets:
                e["history"].append({"at": ev["at"], "event": k, "outcome": "REPEAT"})
                continue
            e.update(decision="ADMIT", admitted_at=ev["at"], last_outcome="PASS", last_pass_at=ev["at"])
        elif k == "REJECT":
            e.update(decision=ev["reason"], rejected_at=ev["at"], reject_note=ev.get("note", ""))
        elif k == "CHECK":
            if ev["outcome"] == "REVIEW":  # librarian 1.12: held until a RESOLVE
                e["held"] = True
                e["open_review"] = idx
            if ev["outcome"] == "UNREACHABLE" and not e.get("admitted_at"):
                e["decision"] = "UNREACHABLE"
            e["last_outcome"] = ev["outcome"]
            e["last_checked_at"] = ev["at"]
            if ev["outcome"] == "PASS":
                e["last_pass_at"] = ev["at"]
        elif k == "SUPERSEDE":
            e["superseded_by"] = ev["by"]
        elif k == "RESOLVE":  # librarian 1.12: a person's resolution of a held entry (validity: the examiner)
            if ev.get("decision") == "ADMIT":
                e.pop("held", None)
                e.pop("open_review", None)
                if not e.get("admitted_at"):
                    e.update(admitted_at=ev["at"])
                e.update(decision="ADMIT", last_outcome="PASS", last_pass_at=ev["at"])
            elif ev.get("decision") == "REJECT":
                e.pop("held", None)
                e.pop("open_review", None)
                e.update(decision="REJECT_RESOLVED", rejected_at=ev["at"])
                e.pop("admitted_at", None)  # librarian 1.13 (C4 point 4): a rejected entry is no longer admitted
        e["history"].append({"at": ev["at"], "event": k, "outcome": ev.get("outcome") or ev.get("reason")})
        e.pop("because", None)
        if "policy" in ev:  # librarian 1.14: the reason behind the latest decision (note088 K3)
            e["because"] = {x: ev[x] for x in ("policy", "obs", "approval_ref") if x in ev}
    out = []
    for e in entries.values():
        e["state"] = state_of(e, now, durable)
        e["freshness"] = round(freshness(e.get("last_pass_at"), e["half_life_days"], now), 4) \
            if e.get("last_pass_at") else None
        out.append(e)
    out.sort(key=lambda e: (e["kind"], e["id"]))
    counts = {}
    for e in out:
        counts[e["state"]] = counts.get(e["state"], 0) + 1
    return {"library": "The Veritas Library", "librarian": VERSION, "built_at": iso(now),
            "half_life_days": HALF_LIFE_DAYS, "counts": counts, "entries": out}


def catalog_digest(cat):
    c = dict(cat)
    c.pop("built_at", None)
    return hashlib.sha256(json.dumps(c, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def write_catalog(cat, path=CATALOG):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cat, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")


# --------------------------------------------------------------------------
# crawlers -> candidates (never admitted directly)
# --------------------------------------------------------------------------

FINDING = re.compile(r"^\s*([PB]\d+[a-z]?)\s*:?\s+(HELD|REFUTED|CONFIRMED)\b")  # Amendment 2
DIGEST = re.compile(r"^\s*DIGEST\s+([0-9a-f]{16,})\s*$")
VERDICT_A2 = re.compile(r"^\s*VERDICT\s+\d+\s+of\s+\d+\s+as registered\b")  # Amendment 2, kept as the A4 control
VERDICT = re.compile(r"^\s*VERDICT\s+(\d+)\s+of\s+(\d+)\s+as registered\b")  # Amendment 4: numerator <= denominator


def parse_line(ln, grammar="A4"):
    """('finding', id, verdict) | ('digest', hex) | ('verdict',) | None. PASS/FAIL alone is never a finding.
    grammar="A2" reproduces the Amendment 2 parser exactly (the Amendment 4 control)."""
    m = FINDING.match(ln)
    if m:  # unchanged in A4; the over-match on prose after the verdict word is a documented limit
        return ("finding", m.group(1), m.group(2))
    d = DIGEST.match(ln)
    if d:
        return ("digest", d.group(1))
    if grammar == "A2":
        return ("verdict",) if VERDICT_A2.match(ln) else None
    v = VERDICT.match(ln)
    if v and count_le(v.group(1), v.group(2)):
        return ("verdict",)
    return None


def count_le(a, b):
    """a <= b for two strings of decimal digits, by value, at any length (A4 fix 1: int() refuses more
    than 4,300 digits by default). Digits are read as int() reads them, so non-ASCII decimals count."""
    a = "".join(str(unicodedata.decimal(ch)) for ch in a).lstrip("0") or "0"
    b = "".join(str(unicodedata.decimal(ch)) for ch in b).lstrip("0") or "0"
    return (len(a), a) <= (len(b), b)


def count_cases():
    """A4 fix 1, F1-b and F1-c as registered. Returns (passed, total, failures)."""
    cases = []
    for n in (4300, 4301, 10000):
        z = "0" * (n - 1)
        cases += [("VERDICT %s0 of %s1 as registered" % (z, z), "verdict"),
                  ("VERDICT %s1 of %s0 as registered" % (z, z), None)]
    cases += [("VERDICT \u0663 of 8 as registered", "verdict"), ("VERDICT 9 of \u0663 as registered", None)]
    for a in range(101):
        for b in range(101):
            want = "verdict" if a <= b else None
            cases += [("VERDICT %d of %d as registered" % (a, b), want),
                      ("VERDICT %04d of %04d as registered" % (a, b), want)]
    bad = []
    for line, want in cases:
        try:
            got = parse_line(line)
            got = got[0] if got else None
        except Exception as e:  # the registered property: never raises
            got = "raised %s" % type(e).__name__
        if got != want:
            bad.append((line[:60], want, got))
    return len(cases) - len(bad), len(cases), bad


PARSER_CASES = [  # registered in note082 Amendment 2, before the code
    ("P1  HELD", "finding"), ("P2: HELD", "finding"), ("P3: CONFIRMED -- scan covered enough", "finding"),
    ("B2 HELD", "finding"), ("P10a REFUTED", "finding"),
    ("VERDICT 7 of 8 as registered (P8 is --sabotage)", "verdict"),
    ("P3 THE TEST FAIL pred vs uniform", None), ("[PASS] TypeA-1 verify, no fail path", None),
    ("controls: PASS", None), ("P1 kx > uniform FAIL", None), ("SELFTEST PASS", None),
    ("P4 is the door", None), ("VERDICT PASS", None),
]
PARSER_CASES_A2 = list(PARSER_CASES)
PARSER_CASES = PARSER_CASES_A2 + [  # registered in note082 Amendment 4, before the code
    ("VERDICT 8 of 3 as registered", None), ("VERDICT 3 of 8 as registered", "verdict"),
    ("P1 HELD is an example, not the result", "finding"),  # documented over-match, kept on purpose
]


def parser_selftest():
    ok = 0
    for line, want in PARSER_CASES:
        got = parse_line(line)
        kind = got[0] if got else None
        good = kind == want
        ok += good
        print("  %s  %-50r -> %s (want %s)" % ("PASS" if good else "FAIL", line, kind, want))
    print("PARSER SELFTEST %d of %d" % (ok, len(PARSER_CASES)))
    return ok == len(PARSER_CASES)


def ci_cmd(script):
    name = os.path.basename(script)
    if name == "note060_reference.py":  # Amendment 1: a portable interpreter name, not a path
        return ["python", script, "--selftest"]
    if name == "note061_reference.py":
        return ["python", script, "."]
    return ["python", script]


def note_status_map():
    """note number -> (status, title, path) from NOTES_INDEX.md rows."""
    rows = {}
    path = os.path.join(REPO, "NOTES_INDEX.md")
    if not os.path.exists(path):
        return rows
    pat = re.compile(r"^\| #(\d{3}) \| \[(.+?)\]\((research_notes/[^)]+|notes/[^)]+)\) \| (.*?) \|")
    with open(path, encoding="utf-8") as f:
        for ln in f:
            m = pat.match(ln)
            if m:
                rows.setdefault(m.group(1), []).append((m.group(4).strip(), m.group(2), m.group(3)))
    return rows


def crawl_estate(observer):
    cands = []
    notes = note_status_map()
    for num in sorted(notes):
        for status, title, path in notes[num]:
            claim = "Principia note #%s is titled “%s”." % (num, title)
            cands.append({"kind": "note", "claim": claim, "title": title,
                          "source": {"url": "https://github.com/holland202/principia-artificialis/blob/main/" + path,
                                     "ref": path},
                          "source_label": status,
                          "check": {"type": "file_contains", "path": path, "text": title}})
    scripts = sorted(f for f in os.listdir(os.path.join(REPO, "scripts")) if re.match(r"note\d{3}_reference\.py$", f))
    for s in scripts:
        rel = "scripts/" + s
        cmd = ci_cmd(rel)
        obs = observer.observe({"type": "reproduce", "cmd": cmd})
        if "lines" not in obs:
            continue
        num = s[4:7]
        label = (notes.get(num) or [("", "", "")])[0][0]
        for ln in obs["lines"]:
            got = parse_line(ln)  # Amendment 2
            if got is None:
                continue
            if got[0] == "finding":
                claim = "Running %s prints “%s”: note %s's prediction %s %s." % (
                    rel, ln, num, got[1], got[2])  # Amendment 1: exact line, ends stripped
                kind, title = "finding", "note %s %s %s" % (num, got[1], got[2])
            elif got[0] == "digest":
                claim = "Running %s prints the result fingerprint %s." % (rel, got[1])
                kind, title = "fact", "note %s digest %s…" % (num, got[1][:12])
            else:
                claim = "Running %s prints its overall registered verdict “%s”." % (rel, ln)
                kind, title = "fact", "note %s verdict" % num
            cands.append({"kind": kind, "claim": claim, "title": title,
                          "source": {"url": "https://github.com/holland202/principia-artificialis/blob/main/" + rel,
                                     "ref": rel},
                          "source_label": label,
                          "check": {"type": "reproduce", "cmd": cmd, "expect_line": ln}})
    return cands


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT) as r:
        return r.read()


def crawl_arxiv(n=60):
    raw = _get("https://export.arxiv.org/api/query?search_query=cat:cs.AI&sortBy=submittedDate"
               "&sortOrder=descending&start=0&max_results=%d" % n)
    root = ET.fromstring(raw)
    cands = []
    for ent in root.findall(ATOM + "entry"):
        aid = ent.find(ATOM + "id").text.strip().rsplit("/abs/", 1)[-1]
        base = re.sub(r"v\d+$", "", aid)
        title = norm(ent.find(ATOM + "title").text)
        author = ent.find(ATOM + "author/" + ATOM + "name")
        published = (ent.find(ATOM + "published").text or "")[:10]
        cands.append({"kind": "paper", "claim": "arXiv:%s is titled “%s”." % (base, title),
                      "title": title,
                      "meta": {"first_author": norm(author.text) if author is not None else None,
                               "published": published, "category": "cs.AI"},
                      "source": {"url": "https://arxiv.org/abs/" + base, "ref": "arXiv:" + base},
                      "source_label": "PREPRINT (not peer reviewed)",
                      "check": {"type": "api_field", "format": "atom", "field": "entry/title",
                                "url": "https://export.arxiv.org/api/query?id_list=" + base,
                                "equals": title}})
    return cands


def crawl_hf(n=30):
    cands, skipped = [], {"model": 0, "dataset": 0}
    for kind, api, page in (("model", "models", ""), ("dataset", "datasets", "datasets/")):
        items = json.loads(_get("https://huggingface.co/api/%s?sort=downloads&direction=-1&limit=%d" % (api, n)))
        for it in items:
            lic = [t for t in it.get("tags", []) if t.startswith("license:")]
            if not lic:
                skipped[kind] += 1
                continue
            hid = it["id"]
            cands.append({"kind": kind,
                          "claim": "Hugging Face %s %s declares the license tag “%s”." % (kind, hid, lic[0]),
                          "title": hid, "meta": {"task": it.get("pipeline_tag")},
                          "source": {"url": "https://huggingface.co/" + page + hid, "ref": "hf:%s/%s" % (kind, hid)},
                          "source_label": "SELF-DECLARED by the uploader",
                          "check": {"type": "api_field", "format": "json", "field": "tags",
                                    "url": "https://huggingface.co/api/%s/%s" % (api, hid), "equals": lic[0]}})
    return cands, skipped


def quarantine_events(cands, at, extra=None):
    out = []
    for c in cands:
        e = dict(c)
        if extra:
            e.update(extra)
        eid = entry_id(e["kind"], e["source"]["ref"], e["claim"])
        out.append({"event": "QUARANTINE", "id": eid, "at": at, "entry": e})
    return out


def _text(v):
    return isinstance(v, str) and bool(v.strip())


def _str(v):  # an expected value may be empty: emptiness is the gate's vacuity rule to record, not intake's
    return isinstance(v, str)


CHECK_FIELDS = {  # librarian 1.4: required fields per check type, with the type each must have
    "reproduce": {"cmd": lambda v: isinstance(v, list) and bool(v) and all(_text(x) for x in v),
                  "expect_line": _str},
    "file_contains": {"path": _text, "text": _str},
    "api_field": {"url": lambda v: _text(v) and v.startswith(("https://", "http://")), "field": _text,
                  "equals": _str, "format": lambda v: v in ("json", "atom")},
    "exists": {"url": lambda v: _text(v) and v.startswith(("https://", "http://"))},
}


def candidate_problems(c):
    """Why a contributed candidate cannot enter quarantine (empty list: it can). Intake only: whether a
    well-formed claim is true is the gate's question, not this one's."""
    if not isinstance(c, dict):
        return ["not an object"]
    out = ["missing or empty %r" % k for k in ("kind", "claim", "title") if not _text(c.get(k))]
    if c.get("kind") not in KINDS:
        out.append("kind %r is not a shelf %s" % (c.get("kind"), KINDS))
    src = c.get("source")
    if not (isinstance(src, dict) and _text(src.get("url")) and _text(src.get("ref"))):
        out.append("source needs non-empty url and ref")
    chk = c.get("check")
    if not isinstance(chk, dict) or not isinstance(chk.get("type"), str) or chk["type"] not in CHECK_FIELDS:
        out.append("check.type must be one of %s" % (tuple(CHECK_FIELDS),))
    else:
        for k, ok in CHECK_FIELDS[chk["type"]].items():
            if k == "format" and k not in chk:
                continue  # api_field format defaults to json
            if not ok(chk.get(k)):
                out.append("check.%s missing or wrong type for %s" % (k, chk["type"]))
    return out


def first_seen(qevents, events):
    """Quarantine events whose id is in neither the ledger nor earlier in the same batch (librarian 1.3:
    1.2 deduplicated only against the ledger, so one file holding a candidate twice wrote it twice)."""
    known = {e["id"] for e in events if e["event"] == "QUARANTINE"}
    out = []
    for q in qevents:
        if q["id"] not in known:
            known.add(q["id"])
            out.append(q)
    return out


def admit_pending(events, observer, at, sabotage=False, supersede=True, guard=True, mutable=None, strict=True,
                  durable=True, reasons=None):
    """Decide every entry still in quarantine (or unreachable). Returns new events.

    Librarian 1.9 (note082 Amendment 7): admitting a finding supersedes every other admitted, not yet
    superseded finding with the same (cmd, prediction id), earlier ones in this batch included.
    supersede=False restores the 1.8 behaviour. Librarian 1.10 (Amendment 8): with guard=True, only an older
    entry whose line is equivalent under the declared mutable fields is superseded; guard=False is 1.9.
    Librarian 1.11 (Amendment 9): with guard and strict (the default), the lineage key includes the source,
    supersession uses strict_equivalent, and an ambiguous observation is CHECK REVIEW, not ADMIT.
    strict=False is 1.10. Librarian 1.14 (note088): with reasons, evidence is stored first and each decision names it;
    the declared fields come from the approved policy. Without reasons (replays) the events are those of 1.13."""
    observer, mutable, name = _with_reasons(observer, mutable, reasons)
    strict = bool(strict and guard)
    cat = fold(events, parse_iso(at))
    live = {}
    for e in cat["entries"]:
        k = finding_key(e, source=strict)
        if k and e.get("admitted_at") and not e.get("superseded_by") and not (durable and e.get("held")):
            live.setdefault(k, []).append((e["id"], e["check"]["expect_line"]))
    new = []
    for e in cat["entries"]:
        if e["decision"] not in ("QUARANTINE", "UNREACHABLE"):
            continue
        if e.get("held") and durable:  # librarian 1.12: only a RESOLVE lifts a review
            continue
        name.begin()
        dec, outcome, twin, note = admission(e["check"], observer, sabotage, kind=e.get("kind"), strict=strict)
        if dec == "REVIEW":
            new.append(name({"event": "CHECK", "id": e["id"], "at": at, "outcome": "REVIEW", "note": note}, e["check"]))
            continue
        if dec == "ADMIT":
            new.append(name({"event": "ADMIT", "id": e["id"], "at": at, "twin": twin, "note": note}, e["check"]))
            k = finding_key(e, source=strict)
            if supersede and k:
                keep = []
                same = strict_equivalent if strict else equivalent
                for old, old_line in live.get(k, []):
                    if not guard or same(e["check"]["cmd"], old_line, e["check"]["expect_line"], mutable):
                        new.append(name({"event": "SUPERSEDE", "id": old, "at": at, "by": e["id"]}, e["check"],
                                        old_line=old_line, new_line=e["check"]["expect_line"]))
                    else:
                        keep.append((old, old_line))
                live[k] = keep + [(e["id"], e["check"]["expect_line"])]
        elif dec == "UNREACHABLE":
            new.append(name({"event": "CHECK", "id": e["id"], "at": at, "outcome": "UNREACHABLE", "note": note}, e["check"]))
        else:
            new.append(name({"event": "REJECT", "id": e["id"], "at": at, "reason": dec, "outcome": outcome,
                             "twin": twin, "note": note}, e["check"]))
    return new


def recheck_admitted(events, observer, at, drift=True, guard=True, mutable=None, strict=True, durable=True, reasons=None):
    """Librarian 1.9: a failed `reproduce` finding whose line only drifted is recorded as DRIFT, not FAIL.
    drift=False restores the 1.8 behaviour. Librarian 1.10 (Amendment 8): with guard=True the class comes from
    guard_class (DRIFT or REVIEW); guard=False is 1.9. Librarian 1.11 (Amendment 9): with drift, guard and
    strict (the default), every `reproduce` check, PASS included, takes its outcome from strict_class, so an
    exact line printed beside a contradicting one is REVIEW. strict=False is 1.10. Librarian 1.14: reasons as above."""
    observer, mutable, name = _with_reasons(observer, mutable, reasons)
    cat = fold(events, parse_iso(at))
    new = []
    for e in cat["entries"]:
        if not e.get("admitted_at") or e.get("superseded_by"):
            continue
        if durable and e.get("held"):  # librarian 1.12: a held entry is not re-checked
            continue
        name.begin()
        obs = observer.observe(e["check"])
        exp = str(e["check"][expected_of(e["check"])])
        outcome = judge(e["check"], obs, exp)
        if drift and guard and strict and e["check"]["type"] == "reproduce":
            cls = strict_class(e["kind"], e["check"].get("cmd"), exp, obs, mutable)
            outcome = {"PASS": "PASS", "DRIFTED": "DRIFT", "REVIEW_REQUIRED": "REVIEW", "FAILED": "FAIL",
                       "UNREACHABLE": "UNREACHABLE"}[cls]
        elif drift and outcome == "FAIL" and e["check"]["type"] == "reproduce":
            cls = guard_class(e["kind"], e["check"].get("cmd"), exp, obs, mutable) if guard \
                else drift_class(e["kind"], exp, obs)
            outcome = {"DRIFTED": "DRIFT", "REVIEW_REQUIRED": "REVIEW"}.get(cls, outcome)
        new.append(name({"event": "CHECK", "id": e["id"], "at": at, "outcome": outcome}, e["check"]))
    return new


def resolve(events, entry_id, decision, by, approval_ref, at, resolvers=None, reasons=None):
    """Librarian 1.12 (note082 Amendment 10): a RESOLVE event for the latest open review of a held entry, or None
    when it may not be written: unknown or unheld entry, unknown decision, resolver not listed, no approval URL.
    Librarian 1.14 (note088): with reasons, the resolvers are the approved policy's, and the event names that policy."""
    if reasons:
        resolvers = reasons.rule.snapshot["resolvers"]
    if decision not in ("ADMIT", "REJECT", "KEEP_REVIEW") or by not in (resolvers or []):
        return None
    if not (isinstance(approval_ref, str) and approval_ref.startswith(("http://", "https://")) and _is_link(approval_ref)):
        return None
    e = {x["id"]: x for x in fold(events, parse_iso(at))["entries"]}.get(entry_id)
    if not e or not e.get("held"):
        return None
    ev = {"event": "RESOLVE", "id": entry_id, "at": at, "review": e["open_review"], "decision": decision,
          "by": by, "approval_ref": approval_ref}
    if reasons:
        ev.update(policy=reasons.rule.id, plog=list(reasons.rule.plog))
    return ev


def canonical(o):
    """Librarian 1.12: the canonical JSON text of the P16 contract (no trailing newline). 1.14: a number that JSON cannot
    write (NaN, infinity) raises ValueError."""
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def sha256_hex(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------
# reasons: the rule in force, the stored evidence, and what each decision names (librarian 1.14, note088)
# --------------------------------------------------------------------------

class NothingDecided(Exception):
    """D1: no decision may be made. args[0] is contract, policy_log, no_rule_in_force, snapshot, code, allowlist or
    log_ahead_of_clock."""


def _refuse(why):
    def hook(x):
        raise ValueError("%s: %s" % (why, str(x)[:60]))
    return hook


def _no_twice(pairs):
    out = dict(pairs)
    return out if len(out) == len(pairs) else _refuse("a key stands twice")([k for k, _ in pairs])


def _finite(text):
    x = float(text)
    return x if abs(x) != float("inf") else _refuse("not a finite number")(text)


def strict_json(raw):
    """Bytes to a JSON value: UTF-8 only, no key twice, no NaN or infinity. ValueError otherwise."""
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_no_twice, parse_constant=_refuse("not JSON"),
                          parse_float=_finite)
    except RecursionError:
        raise ValueError("nested too deeply")


def is_time(x):
    if not (isinstance(x, str) and re.fullmatch("[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", x)):
        return False
    try:
        return bool(parse_iso(x))
    except ValueError:
        return False


def _is_link(x):
    try:
        u = urllib.parse.urlsplit(x) if isinstance(x, str) else None
        return bool(u and u.scheme.lower() in ("http", "https") and u.hostname)
    except ValueError:
        return False


def _texts(x):
    return isinstance(x, list) and all(isinstance(v, str) for v in x)


def _field_ok(f):
    """One declared drift field: {unit: text, min: whole number or null, at: whole number (may be left out)}."""
    return (isinstance(f, dict) and {"unit", "min"} <= set(f) <= {"unit", "min", "at"} and isinstance(f["unit"], str)
            and (f["min"] is None or type(f["min"]) is int) and type(f.get("at", 0)) is int)


def policy_ok(p):
    """Is this a policy snapshot of the P16 contract (schema note082-policy/1), all fields and no others?"""
    if not isinstance(p, dict) or sorted(p) != ["approval_ref", "approved_at", "approved_by", "librarian_sha256", "mutable",
                                                "resolvers", "rule", "schema"]:
        return False
    return (p["schema"] == "note082-policy/1" and isinstance(p["rule"], str) and isinstance(p["approved_by"], str)
            and isinstance(p["librarian_sha256"], str) and re.fullmatch("[0-9a-f]{64}", p["librarian_sha256"]) is not None
            and _is_link(p["approval_ref"]) and is_time(p["approved_at"]) and _texts(p["resolvers"])
            and isinstance(p["mutable"], dict)
            and all(isinstance(fs, list) and all(_field_ok(f) for f in fs) for fs in p["mutable"].values()))


def stored(folder, name, ending):
    """The bytes of a file that is named by its own SHA-256, or None: absent, or not what its name says."""
    path = os.path.join(folder, name + ending)
    if not re.fullmatch("[0-9a-f]{64}", name) or not os.path.isfile(path):
        return None
    with open(path, "rb") as f:
        raw = f.read()
    return raw if sha256_hex(raw) == name else None


def _activation(line, folder, approvers):
    """One policy-log line: None if it is provably no valid activation (skipped), else (effective_from, policy id,
    snapshot), where the snapshot is None if it cannot be shown."""
    try:
        row = strict_json(line)
        if row["event"] != "POLICY" or not isinstance(row["id"], str) or not is_time(row["at"]) or \
                not is_time(row["effective_from"]) or row["effective_from"] < row["at"]:
            return None
    except (ValueError, KeyError, TypeError):
        return None
    raw = stored(folder, row["id"], ".json")
    if raw is None:
        return row["effective_from"], row["id"], None
    try:
        p = strict_json(raw)
    except ValueError:
        return None
    if not policy_ok(p) or p["approved_by"] not in approvers or row["effective_from"] < p["approved_at"]:
        return None
    return row["effective_from"], row["id"], p


def _written_at(line):
    try:
        row = strict_json(line)
        return row["at"] if is_time(row["at"]) else ""
    except (ValueError, KeyError, TypeError):
        return ""


class Rule:
    """The policy in force for one run: its id, its snapshot, the log as it stood ([lines, their SHA-256]), and the folder
    the run's evidence goes to."""

    def __init__(self, pid, snapshot, plog, evidence_folder):
        self.id, self.snapshot, self.plog, self.evidence_folder = pid, snapshot, plog, evidence_folder


def rule_in_force(at, root=HERE, code=None):
    """D1: the Rule a decision made at `at` may rest on, or NothingDecided. `code` is the SHA-256 of the running librarian."""
    try:
        with open(os.path.join(root, os.path.basename(CONTRACT)), "rb") as f:
            c = strict_json(f.read())
        approvers, allowed = c["approvers"], c["code_allowlist"]
        log, policies, codes, evidence = (os.path.join(root, c[k]) for k in ("policy_log", "policy_dir", "code_dir", "obs_dir"))
        if not (_texts(approvers) and _texts(allowed)):
            raise ValueError("lists of text are needed")
    except (OSError, ValueError, KeyError, TypeError):
        raise NothingDecided("contract")
    try:
        with open(log, "rb") as f:
            raw = f.read()
    except OSError:
        raise NothingDecided("policy_log")
    if not raw.endswith(b"\n"):  # empty, or its last line was cut off
        raise NothingDecided("policy_log")
    lines = raw[:-1].split(b"\n")
    if any(_written_at(ln) > at for ln in lines):
        raise NothingDecided("log_ahead_of_clock")
    active = [(a[0], i, a) for i, a in enumerate(_activation(ln, policies, approvers) for ln in lines) if a and a[0] <= at]
    if not active:
        raise NothingDecided("no_rule_in_force")
    _, pid, snapshot = max(active, key=lambda x: x[:2])[2]  # the latest to take effect; of two at once, the later line
    if snapshot is None:
        raise NothingDecided("snapshot")
    if code is None:
        with open(os.path.abspath(__file__), "rb") as f:
            code = sha256_hex(f.read())
    if snapshot["librarian_sha256"] != code or stored(codes, code, ".py") is None:
        raise NothingDecided("code")
    if code not in allowed:
        raise NothingDecided("allowlist")
    return Rule(pid, snapshot, [len(lines), sha256_hex(raw)], evidence)


class Evidence:
    """D2: an Observer whose every observation is stored, read back, and answered from the stored copy.
    `cited` is the observation used since begin()."""

    def __init__(self, observer, folder):
        self.observer, self.folder = observer, folder
        self.cited = None
        self._ids = {}

    def keep(self, obs):
        why = "too large"
        try:
            text = canonical(obs)
        except (ValueError, TypeError, RecursionError):
            text, why = None, "not exact in JSON"
        if text is None or len(text) > MAX_EVIDENCE:
            text = canonical({"key": obs["key"], "unreachable": "what was seen cannot be stored: " + why})
        name = sha256_hex(text)
        if stored(self.folder, name, ".json") is None:
            os.makedirs(self.folder, exist_ok=True)
            path = os.path.join(self.folder, name + ".json")
            put(path + ".part", text.encode("utf-8"))
            os.replace(path + ".part", path)
        return name

    def observe(self, check):
        slot = Observer.slot(check)
        if slot not in self._ids:
            seen = dict(self.observer.observe(check), key=slot[0])
            if "value" in seen:  # of all that the page says, this is one field
                seen.update(format=slot[1], field=slot[2])
            self._ids[slot] = self.keep(seen)
        self.cited = self._ids[slot]
        seen = strict_json(stored(self.folder, self.cited, ".json"))
        del seen["key"]
        return seen


class Reasons:
    """D3: what every decision of one run names."""

    def __init__(self, rule, observer):
        self.rule, self.evidence = rule, Evidence(observer, rule.evidence_folder)

    def begin(self):
        self.evidence.cited = None

    def __call__(self, event, check, **lines):
        if self.evidence.cited is None:  # a check that could never fail is refused unseen
            self.evidence.cited = self.evidence.keep({"key": Observer.key(check), "skipped": event.get("note", "")})
        event.update(lines, policy=self.rule.id, plog=list(self.rule.plog), obs=self.evidence.cited)
        return event


class _NoReasons:
    """The events of librarian 1.13, for replays of runs made before note088."""

    def begin(self):
        pass

    def __call__(self, event, check, **lines):
        return event


def _with_reasons(observer, mutable, reasons):
    """(observer to use, declared drift fields, what adds the names)."""
    if reasons:
        return reasons.evidence, reasons.rule.snapshot["mutable"], reasons
    return observer, load_mutable() if mutable is None else mutable, _NoReasons()


def query(cat, words, limit=20):
    ws = [w.lower() for w in words]
    hits = []
    for e in cat["entries"]:
        if e["state"] in ("REJECTED", "QUARANTINE"):
            continue
        text = (e.get("title", "") + " " + e["claim"]).lower()
        if all(w in text for w in ws):
            hits.append(e)
    rank = {"FRESH": 0, "AGING": 1, "STALE": 2, "DRIFTED": 3, "RENAMED": 3, "REVIEW_REQUIRED": 4, "UNREACHABLE": 5, "FAILED": 6,
            "SUPERSEDED": 7}
    hits.sort(key=lambda e: (rank.get(e["state"], 9), e["id"]))
    return hits[:limit]


# --------------------------------------------------------------------------
# command line
# --------------------------------------------------------------------------

def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    now = utc_now()
    at = iso(now)
    events = read_ledger()
    obs = Observer()
    if cmd == "ingest":  # a contributor's crawler hands in candidates; only the gate can admit them
        if len(rest) < 2 or rest[1] != "--by":
            print("usage: librarian.py ingest CANDIDATES.json --by 'Name (model)'", file=sys.stderr)
            return 2
        by = rest[2] if len(rest) > 2 else ""
        with open(rest[0], encoding="utf-8") as f:
            cands = json.load(f)
        if not isinstance(cands, list):
            print("refused: the file must hold a JSON array of candidates, not %s" % type(cands).__name__,
                  file=sys.stderr)
            return 2
        bad = [(i, why) for i, c in enumerate(cands) for why in candidate_problems(c)[:1]]
        if bad or not by.strip():
            print("refused: malformed candidates %s%s" % (bad[:10], "" if by.strip() else "; --by is required"),
                  file=sys.stderr)
            return 2
        new = first_seen(quarantine_events(cands, at, extra={"contributed_by": by}), events)
        append(new)
        print("candidates %d, new to quarantine %d (contributed by %s)" % (len(cands), len(new), by))
        return 0
    if cmd == "selftest":
        ok = parser_selftest()
        passed, total, bad = count_cases()
        print("COUNT CASES %d of %d%s" % (passed, total, "" if not bad else " FAILED: %r" % bad[:5]))
        return 0 if ok and not bad else 1
    if cmd == "crawl":
        which = rest[0] if rest else "all"
        cands = []
        if which in ("estate", "all"):
            cands += crawl_estate(obs)
        if which in ("arxiv", "all"):
            cands += crawl_arxiv()
        if which in ("hf", "all"):
            c, skipped = crawl_hf()
            cands += c
            print("hf items without a license tag (skipped):", skipped)
        new = first_seen(quarantine_events(cands, at), events)
        append(new)
        print("candidates %d, new to quarantine %d" % (len(cands), len(new)))
        return 0
    if cmd in ("admit", "recheck"):
        try:
            rule = rule_in_force(at)
        except NothingDecided as e:
            print("NOTHING DECIDED: %s" % e.args[0])
            return 3
        new = (admit_pending if cmd == "admit" else recheck_admitted)(events, obs, at, reasons=Reasons(rule, obs))
        append(new)
        print("%s %d under policy %s" % ("decided" if cmd == "admit" else "rechecked", len(new), rule.id[:12]))
    elif cmd == "query":
        cat = fold(events, now)
        for e in query(cat, rest):
            print("[%s] %s  (%s)  %s" % (e["state"], e["claim"], e.get("source_label", ""), e["source"]["url"]))
        return 0
    elif cmd != "fold":
        print("unknown command %r" % cmd, file=sys.stderr)
        return 2
    cat = fold(read_ledger(), now)
    write_catalog(cat)
    print("catalog: %s" % json.dumps(cat["counts"], sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
