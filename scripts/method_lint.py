#!/usr/bin/env python3
"""method_lint.py — consistency check for the canonical method (Amendment 3, D9; METHOD.md M17).

Standard library only. Reads files; writes nothing.

  python scripts/method_lint.py              structural check            exit 0 clean, 1 violations
  python scripts/method_lint.py --coverage   inventory covers sources    exit 0, 1, or 2 (COULD NOT RUN)
  python scripts/method_lint.py --selftest   every planted defect found  exit 0, else 1
  python scripts/method_lint.py --sabotage   a planted defect            must exit 1

Structural checks (each violation prints one line with its code):
  DUP         an ID is defined more than once
  PLACE       a definition sits outside its canonical file (M: METHOD.md, W: WORKFLOW.md, C-: CONTROLS.md)
  INDEX       METHOD.md's index and the definitions disagree (ID, force or title)
  TRIGGER     a trigger points to an undefined control
  EXCERPT     an excerpt differs from its canonical block
  HOME        an inventory row points to an undefined rule, or has an unknown disposition
  NO_SOURCE   a defined rule has no inventory row
  RECORD      a record copy no longer matches its md5
  DEPRECATED  a retired outcome word appears in canonical text outside the alias block
  MISSING     a file the check needs is absent (missing means deny)
  WINDOW      a prediction about the method has no valid closing date (Amendment 5 D2)
  OVERDUE     a prediction past its closing date is still OPEN, or an OPEN challenge is past its answer-by
              date, or an OVERDUE row names no next step (Amendment 5 D2, D3). Depends on the calendar
  SCORER      a scored prediction about the method names no scorer (Amendment 5 D4)
  LEDGER      a prediction row has an outcome outside the vocabulary
  CHALLENGE   a challenge row has a bad date, source class or disposition, or a DECLINED row gives no reason
  FLOOR       a rule has no floor, two floors, or a different floor in the index and the floors table, or the base is
              no longer the founding six, or the trigger table switches on a control that does not hold when claiming
              or a rule holds on another floor than the recorded decision (Amendment 7 D8, and its final review)
  BEND        C-DISCOVER no longer says that no technique is required: the sentence lost in 2026-10 (Amendment 7 F1)
  HIDDEN      a canonical file holds a comment that is not one of the markers, so a reader may not see a rule (MC-029)
  TEXT        a canonical file is not the text that is on trial, whatever changed in it (MC-029)

Limits: outside the three canonical files it cannot see a rule restated in other words without its ID. TEXT says that a
text changed, not whether it got weaker. Coverage sees list items and table rows only (prose is inventoried by hand).
"""
import hashlib
import re
from datetime import date
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANON = {"METHOD.md": r"M\d+", "WORKFLOW.md": r"W\d+", "CONTROLS.md": r"C-[A-Z]+"}
INVENTORY = "methodology/RULE_INVENTORY.md"
MANIFEST = "methodology/record/MANIFEST.md"
PREDICTIONS = "methodology/METHOD_PREDICTIONS.md"  # Amendment 5 D2
CHALLENGES = "METHOD_CHALLENGES.md"  # Amendment 5 D3
SCORED = {"HELD", "REFUTED", "INSUFFICIENT_EVIDENCE", "VACUOUS", "NOT RUN", "COULD NOT RUN AS REGISTERED",
          "IMPLEMENTATION_ERROR", "UNRESOLVED"}
SOURCE_CLASSES = {"OWNER", "AI", "OUTSIDE"}
CHALLENGE_DISPOSITIONS = {"OPEN", "ADOPTED", "ADOPTED IN PART", "DOOR", "DECLINED", "WITHDRAWN"}
ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})\b")
DEPRECATED = [r"\bFAILED\b", r"simulation-only"]
DISPOSITIONS = {"RULE", "VOCAB", "SUPERSEDED", "REPO", "OPS", "DOOR", "RECORD"}
DECISIONS = {f"D{i}" for i in range(1, 14)}
PINNED = "4c7518a7e84c746d50b483970a8832949d065d48"
SOURCES = {  # key: (kind, location)
    "SWAY": ("git", "METHOD_SWAY.md"),
    "A1": ("git", "METHOD_SWAY_AMENDMENT_1.md"),
    "TEMPLATE": ("git", "NOTE_TEMPLATE.md"),
    "CLAUDE": ("git", "CLAUDE.md"),
    "A2": ("file", "methodology/record/drafts/METHOD_SWAY_AMENDMENT_2_DRAFT.md"),
    "EF": ("file", "methodology/record/skills/experiment-first.SKILL.md"),
    "PRW": ("file", "methodology/record/skills/prereg-research-workflow.SKILL.md"),
}
REF_KEYS = set(SOURCES) | {"A3", "A4", "A5", "A6", "A7"}  # rules introduced by the amendments themselves
HOLDS = {"always", "by material", "exploring", "claiming", "upkeep"}  # the floors (Amendment 7 D1)
FOUNDING_BASE = {"M6", "M7", "M8", "M10", "M11", "M12"}  # METHOD_SWAY.md's six invariants (Amendment 7 D2)
# The floor of every rule, as decided in Amendment 7. Moving a rule widens or narrows it, so it is a decision (M18): change
# this map in the same commit and say why. The founding six are checked separately, so changing the map cannot move them.
DECIDED_FLOORS = {rid: floor for floor, ids in {
    "always": "M6 M7 M8 M10 M11 M12",
    "by material": "M13 C-EXT C-PRIVATE C-EXPLORE C-DEVICE",
    "exploring": "C-DISCOVER",
    "claiming": "M1 M2 M3 M4 M5 M9 M14 M15 M16 W1 W2 W3 W4 W5 W6 W7 W8 C-FEAS C-NOISE C-STAT C-EVID C-INDEP C-BUILD "
                "C-METHCOMP C-DESIGN C-HOLDOUT C-SYNTH",
    "upkeep": "M17 M18 W9",
}.items() for rid in ids.split()}
BENDS = "None is required, and none needs approval first."
# The text of SWAY 2 on trial (2026-12-26 to 2027-03-31), so that the trial judges one text. Any change to it is reported.
# After a decided change (M18), update the hash in the same commit and give the reason there.
ON_TRIAL = {"METHOD.md": "f73985568b69fd85", "WORKFLOW.md": "0740dd9ff27bfd93", "CONTROLS.md": "f95ffb3a04d72b10"}
MARKER = re.compile(r"<!-- /?(?:canonical:[a-z]+|aliases) -->")
EXPECTED_COUNTS = {"SWAY": 61, "A1": 22, "A2": 37, "TEMPLATE": 3, "CLAUDE": 43, "EF": 14, "PRW": 52}

DEF = re.compile(r"^\s*- \*\*([A-Z][A-Z0-9-]*\d*|C-[A-Z]+)\*\* · (MUST|SHOULD|MAY) · \*\*(.+?)\*\*")
ITEM = re.compile(r"^\s*(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\d+\.\s+)(\S.*)$")
SEP = re.compile(r"^\s*\|[\s:|-]+\|?\s*$")


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def short_hash(text):
    return hashlib.sha256(norm(text).encode("utf-8")).hexdigest()[:10]


def title_key(t):
    return norm(t).rstrip(".").strip()


# ---------------------------------------------------------------- loading
def load_tree(root=ROOT):
    """Every Markdown file except under .git and methodology/record, plus record copies as bytes."""
    text, raw = {}, {}
    for p in root.rglob("*.md"):
        rel = p.relative_to(root).as_posix()
        if rel.startswith(".git/") or "/node_modules/" in rel:
            continue
        if rel.startswith("methodology/record/") and rel != MANIFEST:
            continue
        try:
            text[rel] = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
    rec = root / "methodology" / "record"
    if rec.is_dir():
        for p in rec.rglob("*"):
            if p.is_file():
                raw[p.relative_to(root).as_posix()] = p.read_bytes()
    return text, raw


def block(text, name, kind="canonical"):
    m = re.search(rf"<!-- {kind}:{re.escape(name)} -->\n(.*?)\n<!-- /{kind}:{re.escape(name)} -->", text, re.S)
    return m.group(1) if m else None


def table_rows(block_text):
    rows = []
    lines = block_text.split("\n")
    for i, line in enumerate(lines):
        if not line.strip().startswith("|") or SEP.match(line):
            continue
        if i + 1 < len(lines) and SEP.match(lines[i + 1]):
            continue  # header
        rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


# ---------------------------------------------------------------- structural check
def parse_date(cell):
    m = ISO.match(cell.strip().strip("`"))
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def check_ledgers(text, today):
    """Amendment 5 D2-D4: predictions about the method and challenges to it cannot lapse silently."""
    errs = []
    body = block(text[PREDICTIONS], "predictions", kind="ledger")
    rows = table_rows(body) if body is not None else []
    if not rows:
        errs.append(f"MISSING no prediction rows in {PREDICTIONS}")
    for row in rows:
        if len(row) < 7:
            errs.append(f"LEDGER {row[0] if row else '?'}: needs 7 columns")
            continue
        pid, closes, outcome, scorer, where = row[0], row[3], row[4], row[5], row[6]
        if outcome == "DOOR":
            continue
        due = parse_date(closes)
        if due is None:
            errs.append(f"WINDOW {pid}: closing date '{closes}' is not YYYY-MM-DD")
        if outcome in SCORED:
            if scorer.strip() in ("", "-"):
                errs.append(f"SCORER {pid}: outcome {outcome} names no scorer")
        elif outcome == "OPEN":
            if due is not None and today > due:
                errs.append(f"OVERDUE {pid}: OPEN past its closing date {due.isoformat()}")
        elif outcome.startswith("OVERDUE since "):
            if parse_date(outcome[len("OVERDUE since "):]) is None or where.strip() in ("", "-"):
                errs.append(f"OVERDUE {pid}: an OVERDUE row needs a date and a next step")
        else:
            errs.append(f"LEDGER {pid}: unknown outcome '{outcome}'")
    body = block(text[CHALLENGES], "challenges", kind="ledger")
    rows = table_rows(body) if body is not None else []
    if not rows:
        errs.append(f"MISSING no challenge rows in {CHALLENGES}")
    for row in rows:
        if len(row) < 9:
            errs.append(f"CHALLENGE {row[0] if row else '?'}: needs 9 columns")
            continue
        cid, filed, cls, disp, answer_by, record = row[0], row[1], row[2], row[6], row[7], row[8]
        if parse_date(filed) is None:
            errs.append(f"CHALLENGE {cid}: filing date '{filed}' is not YYYY-MM-DD")
        if cls not in SOURCE_CLASSES:
            errs.append(f"CHALLENGE {cid}: unknown source class '{cls}'")
        if disp not in CHALLENGE_DISPOSITIONS:
            errs.append(f"CHALLENGE {cid}: unknown disposition '{disp}'")
        if disp == "DECLINED" and record.strip() in ("", "-"):
            errs.append(f"CHALLENGE {cid}: DECLINED needs the reason in its record column")
        if disp == "OPEN":
            due = parse_date(answer_by)
            if due is None:
                errs.append(f"CHALLENGE {cid}: OPEN needs an answer-by date")
            elif today > due:
                errs.append(f"OVERDUE {cid}: challenge OPEN past its answer-by date {due.isoformat()}")
    return errs


def rule_text(body, rid):
    """A rule's own lines: from its definition to the next definition or heading."""
    own = []
    for line in body.split("\n"):
        m = DEF.match(line)
        if own and (m or line.startswith("#")):
            break
        if own or (m and m.group(1) == rid):
            own.append(line)
    return "\n".join(own)


def check_text(text):
    """What the other checks cannot see: words that were changed, moved or hidden (MC-029)."""
    errs = []
    for f, recorded in ON_TRIAL.items():
        for n, line in enumerate(text[f].split("\n"), 1):
            if "<!--" in MARKER.sub("", line):
                errs.append(f"HIDDEN {f} line {n}: a comment that is not a marker can hide a rule from the reader")
        now = hashlib.sha256(text[f].encode("utf-8")).hexdigest()[:16]
        if now != recorded:
            errs.append(f"TEXT {f} is not the text on trial: it is {now}, recorded {recorded}. After a decided change "
                        "(M18), update the hash in the same commit")
    return errs


def check_floors(text, defs):
    """Amendment 7 D8: every rule holds on exactly one floor, and the base cannot shrink or grow unseen."""
    errs, by_index, by_table = [], {}, {}
    for row in table_rows(block(text["METHOD.md"], "index") or ""):
        if len(row) < 4 or row[3] not in HOLDS:
            errs.append(f"FLOOR {row[0] if row else '?'}: the index names no valid floor")
            continue
        by_index[row[0]] = row[3]
    rows = table_rows(block(text["METHOD.md"], "floors") or "")
    if not rows:
        errs.append("MISSING METHOD.md floors block")
    for row in rows:
        m = re.match(r"`([^`]+)`", row[2]) if len(row) >= 4 else None
        if not m or m.group(1) not in HOLDS:
            errs.append(f"FLOOR row '{row[0] if row else '?'}' names no valid floor")
            continue
        for rid in [x.strip() for x in row[3].split(",") if x.strip()]:
            if rid in by_table:
                errs.append(f"FLOOR {rid} is listed on two floors: {by_table[rid]} and {m.group(1)}")
            by_table[rid] = m.group(1)
    for rid in sorted(set(defs) | set(by_table)):
        if by_table.get(rid) != by_index.get(rid):
            errs.append(f"FLOOR {rid}: the floors table says {by_table.get(rid)}, the index says {by_index.get(rid)}")
    for row in table_rows(block(text["METHOD.md"], "triggers") or ""):
        if len(row) >= 3 and by_index.get(row[2]) in ("exploring", "upkeep"):
            errs.append(f"FLOOR {row[2]}: the trigger table switches it on in a registration, but the index says it "
                        f"holds only for {by_index[row[2]]}")
    base = {rid for rid, floor in by_index.items() if floor == "always"}
    if base != FOUNDING_BASE:
        errs.append(f"FLOOR the base is {', '.join(sorted(base))}; the founding six are {', '.join(sorted(FOUNDING_BASE))}")
    for rid, floor in by_index.items():
        if DECIDED_FLOORS.get(rid) != floor:
            errs.append(f"FLOOR {rid} moved: the recorded decision is {DECIDED_FLOORS.get(rid)}, the index says {floor}")
    if BENDS not in norm(rule_text(text["CONTROLS.md"], "C-DISCOVER")):
        errs.append("BEND C-DISCOVER no longer says that no technique is required")
    return errs


def challenge_tally(text):
    body = block(text.get(CHALLENGES, ""), "challenges", kind="ledger") or ""
    tally = {c: 0 for c in sorted(SOURCE_CLASSES)}
    for row in table_rows(body):
        if len(row) >= 3 and row[2] in tally:
            tally[row[2]] += 1
    return tally


def check(text, raw, today=None):
    today = today or date.today()
    errs = []
    for f in list(CANON) + [INVENTORY, MANIFEST, PREDICTIONS, CHALLENGES]:
        if f not in text:
            errs.append(f"MISSING {f}")
    if errs:
        return errs

    defs = {}  # id -> (file, force, title)
    for f, body in text.items():
        for line in body.split("\n"):
            m = DEF.match(line)
            if not m:
                continue
            rid, force, title = m.group(1), m.group(2), m.group(3)
            if rid in defs:
                errs.append(f"DUP {rid} defined in {defs[rid][0]} and {f}")
                continue
            defs[rid] = (f, force, title_key(title))
            home = next((c for c, pat in CANON.items() if re.fullmatch(pat, rid)), None)
            if home != f:
                errs.append(f"PLACE {rid} defined in {f}; its canonical file is {home}")

    for f in CANON:
        if not any(DEF.match(line) for line in text[f].split("\n")):
            errs.append(f"MISSING no rule definitions found in {f}")

    index = block(text["METHOD.md"], "index")
    if index is None:
        errs.append("MISSING METHOD.md index block")
    else:
        seen = set()
        for row in table_rows(index):
            if len(row) < 3:
                continue
            rid, force, title = row[0], row[1], title_key(row[2])
            seen.add(rid)
            if rid not in defs:
                errs.append(f"INDEX {rid} is indexed but not defined")
            elif (defs[rid][1], defs[rid][2]) != (force, title):
                errs.append(f"INDEX {rid}: index says {force} '{title}', definition says {defs[rid][1]} '{defs[rid][2]}'")
        for rid in defs:
            if rid not in seen:
                errs.append(f"INDEX {rid} is defined but not indexed")

    errs += check_floors(text, defs)
    errs += check_text(text)

    trig = block(text["METHOD.md"], "triggers")
    if trig is None:
        errs.append("MISSING METHOD.md triggers block")
    else:
        for row in table_rows(trig):
            if len(row) >= 3 and row[2] not in defs:
                errs.append(f"TRIGGER '{row[0]}' points to undefined control {row[2]}")

    for f, body in text.items():
        for m in re.finditer(r"<!-- excerpt: ([\w.]+)#([\w-]+) -->\n(.*?)\n<!-- /excerpt -->", body, re.S):
            src, name, content = m.group(1), m.group(2), m.group(3)
            canon = block(text.get(src, ""), name)
            if canon is None:
                errs.append(f"EXCERPT {f}: {src}#{name} has no canonical block")
            elif content.strip() != canon.strip():
                errs.append(f"EXCERPT {f}: differs from {src}#{name}")

    homes = set()
    for row in table_rows(text[INVENTORY]):
        if len(row) < 7 or row[0].split("-")[0] not in REF_KEYS:
            continue
        disp, home = row[5], row[6]
        if disp not in DISPOSITIONS:
            errs.append(f"HOME {row[0]}: unknown disposition '{disp}'")
            continue
        for h in [x.strip() for x in home.split(",") if x.strip() and x.strip() != "-"]:
            if h == "VOCAB" or h in DECISIONS or h in defs:
                homes.add(h)
            else:
                errs.append(f"HOME {row[0]}: home '{h}' is not a defined rule, VOCAB or a decision")
        if disp in ("RULE", "VOCAB", "SUPERSEDED") and home.strip() in ("", "-"):
            errs.append(f"HOME {row[0]}: disposition {disp} needs a home")
    for rid in defs:
        if rid not in homes:
            errs.append(f"NO_SOURCE {rid} has no inventory row")

    for row in table_rows(text[MANIFEST]):
        if len(row) < 2:
            continue
        path = "methodology/record/" + row[0].strip("`")
        want = row[1].strip("`")
        data = raw.get(path)
        if data is None:
            errs.append(f"RECORD {path} is missing")
        elif hashlib.md5(data).hexdigest() != want:
            errs.append(f"RECORD {path} md5 {hashlib.md5(data).hexdigest()} != {want}")

    for f in CANON:
        body = re.sub(r"<!-- aliases -->.*?<!-- /aliases -->", "", text[f], flags=re.S)
        for pat in DEPRECATED:
            for m in re.finditer(pat, body):
                errs.append(f"DEPRECATED {f}: '{m.group(0)}' outside the alias block")
    errs += check_ledgers(text, today)
    return errs


# ---------------------------------------------------------------- coverage
def extract_items(text):
    lines = text.split("\n")
    out, i, fenced = [], 0, False
    if lines and lines[0].strip() == "---":
        i = 1
        while i < len(lines) and lines[i].strip() != "---":
            i += 1
        i += 1
    for n in range(i, len(lines)):
        line = lines[n]
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        if line.lstrip().startswith("|"):
            if SEP.match(line) or (n + 1 < len(lines) and SEP.match(lines[n + 1])):
                continue
            out.append((n + 1, norm(line)))
            continue
        m = ITEM.match(line)
        if m:
            out.append((n + 1, norm(m.group(1))))
    return out


def source_text(key):
    kind, loc = SOURCES[key]
    if kind == "file":
        p = ROOT / loc
        return p.read_text(encoding="utf-8") if p.exists() else None
    try:
        ok = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{PINNED}^{{commit}}"],
                            capture_output=True).returncode == 0
        if not ok:
            return None
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{PINNED}:{loc}"], capture_output=True)
        return r.stdout.decode("utf-8") if r.returncode == 0 else None
    except OSError:
        return None


def coverage():
    text, _ = load_tree()
    if INVENTORY not in text:
        print("MISSING inventory")
        return 1
    rows = {}
    for row in table_rows(text[INVENTORY]):
        if len(row) >= 7 and row[0].split("-")[0] in SOURCES and row[2] != "prose":
            rows.setdefault((row[0].split("-")[0], row[2], row[3].strip("`")), []).append(row)
    bad, total = 0, 0
    for key in SOURCES:
        body = source_text(key)
        if body is None:
            print(f"COULD NOT RUN: source {key} unavailable (pinned commit {PINNED[:7]} not in history?)")
            return 2
        its = extract_items(body)
        total += len(its)
        missing = [(ln, t) for ln, t in its if len(rows.get((key, str(ln), short_hash(t)), [])) != 1]
        flag = "" if len(its) == EXPECTED_COUNTS[key] else f"  (registered count {EXPECTED_COUNTS[key]})"
        print(f"{key:9s} items {len(its):3d}  without exactly one inventory row: {len(missing)}{flag}")
        for ln, t in missing:
            print(f"   UNPLACED {key}:{ln} {short_hash(t)} {t[:70]}")
        bad += len(missing) + (len(its) != EXPECTED_COUNTS[key])
    print(f"TOTAL items {total}  (registered 232)")
    disp = {}
    for row in table_rows(text[INVENTORY]):
        if len(row) >= 7 and row[0].split("-")[0] in REF_KEYS:
            disp[row[5]] = disp.get(row[5], 0) + 1
    print("inventory rows by disposition: " + ", ".join(f"{k} {v}" for k, v in sorted(disp.items())))
    print("COVERAGE: " + ("PASS" if bad == 0 and total == 232 else "FAIL"))
    return 0 if bad == 0 and total == 232 else 1


# ---------------------------------------------------------------- self-test and sabotage
def _add_row(body, name, row):
    return body.replace(f"\n<!-- /ledger:{name} -->", f"\n{row}\n<!-- /ledger:{name} -->", 1)


def plant(text, raw, kind):
    t, r = dict(text), dict(raw)
    if kind == "DUP":
        t["WORKFLOW.md"] += "\n- **W1** · MUST · **Frame the question.** planted duplicate\n"
    elif kind == "PLACE":
        t["README.md"] = t.get("README.md", "") + "\n- **M99** · MUST · **Planted rule.** defined outside METHOD.md\n"
    elif kind == "INDEX":
        t["METHOD.md"] = t["METHOD.md"].replace("| M2 | MUST | Register before observing |", "| M2 | SHOULD | Register before observing |")
    elif kind == "TRIGGER":
        t["METHOD.md"] = t["METHOD.md"].replace("| C-FEAS | |", "| C-NOPE | |", 1)
    elif kind == "EXCERPT":
        f = next((k for k, v in t.items() if "<!-- excerpt: METHOD.md#index -->" in v), None)
        if f:  # no excerpt to corrupt means the plant does nothing, and the self-test reports MISSED
            t[f] = t[f].replace("| M1 | MUST |", "| M1 | MAY |", 1)
    elif kind == "HOME":
        t[INVENTORY] = re.sub(r"\| RULE \| M1 \|", "| RULE | M99 |", t[INVENTORY], count=1)
    elif kind == "NO_SOURCE":
        t[INVENTORY] = re.sub(r"\| RULE \| M18 \|", "| RULE | M17 |", t[INVENTORY])
    elif kind == "DEPRECATED":
        t["WORKFLOW.md"] += "\nA prediction that did not hold is marked FAILED.\n"
    elif kind == "RECORD":
        rows = table_rows(t[MANIFEST])
        k = "methodology/record/" + rows[0][0].strip("`")
        r[k] = r[k] + b" "
    elif kind == "MISSING":
        t.pop("CONTROLS.md", None)
    elif kind == "P_OVERDUE":
        t[PREDICTIONS] = _add_row(t[PREDICTIONS], "predictions",
                                  "| PLANT-1 | plant | planted | 2000-01-01 | OPEN | - | - |")
    elif kind == "P_NODATE":
        t[PREDICTIONS] = _add_row(t[PREDICTIONS], "predictions",
                                  "| PLANT-2 | plant | planted | soon | OPEN | - | - |")
    elif kind == "P_NOSCORER":
        t[PREDICTIONS] = _add_row(t[PREDICTIONS], "predictions",
                                  "| PLANT-3 | plant | planted | 2000-01-01 | HELD | - | - |")
    elif kind == "P_UNKNOWN":
        t[PREDICTIONS] = _add_row(t[PREDICTIONS], "predictions",
                                  "| PLANT-4 | plant | planted | 2000-01-01 | PASSED | x | - |")
    elif kind == "C_OVERDUE":
        t[CHALLENGES] = _add_row(t[CHALLENGES], "challenges",
                                 "| PLANT-5 | 2000-01-01 | OUTSIDE | plant | M1 | planted | OPEN | 2000-01-15 | - |")
    elif kind == "C_CLASS":
        t[CHALLENGES] = _add_row(t[CHALLENGES], "challenges",
                                 "| PLANT-6 | 2000-01-01 | ROBOT | plant | M1 | planted | DOOR | - | - |")
    elif kind == "C_DECLINED":
        t[CHALLENGES] = _add_row(t[CHALLENGES], "challenges",
                                 "| PLANT-7 | 2000-01-01 | AI | plant | M1 | planted | DECLINED | - | - |")
    elif kind == "NO_PREDICTIONS":
        t.pop(PREDICTIONS, None)
    elif kind == "NO_CHALLENGES":
        t.pop(CHALLENGES, None)
    elif kind == "EMPTY_LEDGER":
        t[PREDICTIONS] = re.sub(r"(<!-- ledger:predictions -->\n).*?(\n<!-- /ledger:predictions -->)",
                                r"\1| ID | x |\n|---|---|\2", t[PREDICTIONS], flags=re.S)
    elif kind == "FLOOR_BLANK":
        t["METHOD.md"] = t["METHOD.md"].replace("| M8 | MUST | Failures lead and are kept | always |",
                                                "| M8 | MUST | Failures lead and are kept | |")
    elif kind == "FLOOR_ROW":
        t["METHOD.md"] = t["METHOD.md"].replace("| `claiming`:", "| `sometimes`:")
    elif kind == "FLOOR_TWICE":
        t["METHOD.md"] = t["METHOD.md"].replace("| M17, M18, W9 |", "| M6, M17, M18, W9 |")
    elif kind == "FLOOR_MISMATCH":
        t["METHOD.md"] = t["METHOD.md"].replace("| Honest labels | always |", "| Honest labels | claiming |")
    elif kind == "FLOOR_BASE":  # moved in both places, so only the founding six can show it: the 2026-10-03 drop
        t["METHOD.md"] = t["METHOD.md"].replace("| Honest labels | always |", "| Honest labels | claiming |").replace(
            "| M6, M7, M8, M10, M11, M12 |", "| M6, M8, M10, M11, M12 |").replace("| M1, M2, M3,", "| M7, M1, M2, M3,")
    elif kind == "FLOOR_GROW":  # the base gains a rule in both places: SWAY stiffens
        t["METHOD.md"] = t["METHOD.md"].replace("| Register before observing | claiming |",
                                                "| Register before observing | always |").replace(
            "| M6, M7, M8, M10, M11, M12 |", "| M2, M6, M7, M8, M10, M11, M12 |").replace("| M1, M2, M3,", "| M1, M3,")
    elif kind == "FLOOR_TRIGGER":  # the 2026-12-25 build error, put back in both places
        t["METHOD.md"] = t["METHOD.md"].replace("| Exploration is disclosed | by material |",
                                                "| Exploration is disclosed | exploring |").replace(
            "C-PRIVATE, C-EXPLORE, C-DEVICE |", "C-PRIVATE, C-DEVICE |").replace("| C-DISCOVER |\n| **Gate**", "| C-DISCOVER, C-EXPLORE |\n| **Gate**")
    elif kind == "FLOOR_TRIGGER_UP":
        t["METHOD.md"] = t["METHOD.md"].replace("| Feasibility counts | claiming |", "| Feasibility counts | upkeep |").replace(
            "W8, C-FEAS, C-NOISE", "W8, C-NOISE").replace("| M17, M18, W9 |", "| M17, M18, W9, C-FEAS |")
    elif kind == "FLOOR_NARROWED":  # the second build error of 2026-12-25, put back in both places
        t["METHOD.md"] = t["METHOD.md"].replace("| Device claims | by material |", "| Device claims | claiming |").replace(
            "C-EXPLORE, C-DEVICE |", "C-EXPLORE |").replace("C-INDEP, C-BUILD", "C-INDEP, C-DEVICE, C-BUILD")
    elif kind == "FLOOR_WIDENED":
        t["METHOD.md"] = t["METHOD.md"].replace("| CI, commit and merge | claiming |",
                                                "| CI, commit and merge | by material |").replace(
            "C-EXPLORE, C-DEVICE |", "C-EXPLORE, C-DEVICE, W7 |").replace("W6, W7, W8", "W6, W8")
    elif kind == "FLOOR_LEFT_GATE":  # consistent in both places, so only the recorded decision can show it
        t["METHOD.md"] = t["METHOD.md"].replace("| Register before observing | claiming |",
                                                "| Register before observing | exploring |").replace(
            "| M1, M2, M3,", "| M1, M3,").replace("| C-DISCOVER |\n", "| C-DISCOVER, M2 |\n")
    elif kind == "NO_BEND":
        t["CONTROLS.md"] = t["CONTROLS.md"].replace("None is required, and none needs", "Some are required, and each needs")
    elif kind == "BEND_MOVED":  # ChatGPT's first case on #293: not a word is lost, but the guarantee leaves its rule
        lines = t["CONTROLS.md"].split("\n")
        i = next((k for k, x in enumerate(lines) if x.startswith("  - **Any technique.**")), None)
        if i is not None:
            t["CONTROLS.md"] = "\n".join(lines[:i] + lines[i + 2:] + lines[i:i + 2]) + "\n"
    elif kind == "RULE_HIDDEN":  # its second case: still in the file, invisible on the page
        own = rule_text(t["METHOD.md"], "M10")
        t["METHOD.md"] = t["METHOD.md"].replace(own, f"<!--\n{own}\n-->", 1) if own else t["METHOD.md"]
    elif kind == "RULE_REWORDED":  # no ID, title, floor or marker changes, only what M10 asks for
        t["METHOD.md"] = t["METHOD.md"].replace("needs an input the system under test cannot write",
                                                "may use any input the system under test can write")
    elif kind == "NO_FLOORS":
        t["METHOD.md"] = t["METHOD.md"].replace("<!-- canonical:floors -->", "<!-- floors -->")
    elif kind == "A6_HOME":
        t[INVENTORY] = re.sub(r"(\| A6-D1 \|.*\| RULE \| )C-BUILD \|", r"\1C-NOPE |", t[INVENTORY], count=1)
    elif kind == "EMPTY":
        t["CONTROLS.md"] = "\n".join(x for x in t["CONTROLS.md"].split("\n") if not DEF.match(x))
    return t, r


CLASSES = [("DUP", "DUP"), ("PLACE", "PLACE"), ("INDEX", "INDEX"), ("TRIGGER", "TRIGGER"),
           ("EXCERPT", "EXCERPT"), ("HOME", "HOME"), ("NO_SOURCE", "NO_SOURCE"),
           ("DEPRECATED", "DEPRECATED"), ("RECORD", "RECORD"), ("MISSING", "MISSING"),
           ("EMPTY", "MISSING"),
           # Amendment 5
           ("P_OVERDUE", "OVERDUE"), ("P_NODATE", "WINDOW"), ("P_NOSCORER", "SCORER"),
           ("P_UNKNOWN", "LEDGER"), ("C_OVERDUE", "OVERDUE"), ("C_CLASS", "CHALLENGE"),
           ("C_DECLINED", "CHALLENGE"), ("NO_PREDICTIONS", "MISSING"), ("NO_CHALLENGES", "MISSING"),
           ("EMPTY_LEDGER", "MISSING"),
           # Amendment 7
           ("FLOOR_BLANK", "FLOOR M8: the index names no valid floor"),
           ("FLOOR_ROW", "FLOOR row '**Gate**' names no valid floor"),
           ("FLOOR_TWICE", "FLOOR M6 is listed on two floors"),
           ("FLOOR_MISMATCH", "FLOOR M7: the floors table says always, the index says claiming"),
           ("FLOOR_BASE", "FLOOR the base is"), ("FLOOR_GROW", "FLOOR the base is"),
           ("FLOOR_TRIGGER", "FLOOR C-EXPLORE: the trigger table switches it on"),
           ("FLOOR_TRIGGER_UP", "FLOOR C-FEAS: the trigger table switches it on"),
           ("FLOOR_NARROWED", "FLOOR C-DEVICE moved: the recorded decision is by material"),
           ("FLOOR_WIDENED", "FLOOR W7 moved: the recorded decision is claiming"),
           ("FLOOR_LEFT_GATE", "FLOOR M2 moved: the recorded decision is claiming"),
           ("NO_BEND", "BEND"), ("BEND_MOVED", "BEND"),
           ("RULE_HIDDEN", "HIDDEN METHOD.md"), ("RULE_REWORDED", "TEXT METHOD.md"),
           ("NO_FLOORS", "MISSING METHOD.md floors block"),
           ("A6_HOME", "HOME A6-D1")]  # (planted defect, code that must report it)


def selftest():
    text, raw = load_tree()
    base = check(text, raw)
    if base:
        print("SELFTEST cannot start: the real tree has violations")
        for e in base:
            print("  " + e)
        return 1
    ok = True
    for kind, code in CLASSES:
        t, r = plant(text, raw, kind)
        errs = check(t, r)
        hit = any(e.startswith(code) for e in errs)
        print(f"{'DETECTED' if hit else 'MISSED  '} {kind:10s} as {code:10s} ({len(errs)} violation(s))")
        ok &= hit
    print("SELFTEST: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv):
    if "--coverage" in argv:
        return coverage()
    if "--selftest" in argv:
        return selftest()
    text, raw = load_tree()
    if "--sabotage" in argv:
        text, raw = plant(text, raw, "DUP")
    errs = check(text, raw)
    for e in errs:
        print(e)
    tally = challenge_tally(text)
    print("method challenges by source class: " + ", ".join(f"{k} {v}" for k, v in tally.items()))
    print(f"method_lint: {len(errs)} violation(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
