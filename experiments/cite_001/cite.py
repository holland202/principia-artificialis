#!/usr/bin/env python3
"""CITE-001: are the papers our own texts cite there, named rightly, and still standing? Registered in docs/CITE-001_PREREG.md.

  python experiments/cite_001/cite.py --collect    finds the numbers, asks arXiv, stores its answers in results/cite_001/ (about 12 minutes)
  python experiments/cite_001/cite.py              classes every pair of number and file from the stored answers, no network
  python experiments/cite_001/cite.py --older      asks once more for the titles of earlier versions that arXiv refused
  python experiments/cite_001/cite.py --look       prints what a reader has to look at, both sides
  python experiments/cite_001/cite.py --selftest   planted cases; exit 0 only if all come out as registered

Stdlib only. Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import collections
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "results", "cite_001")
UA = "principia-artificialis citation check (https://github.com/holland202/principia-artificialis)"
ATOM = "{http://www.w3.org/2005/Atom}"
NEW = r"\d{4}\.\d{4,5}"
OLD = r"[a-z][a-z-]*(?:\.[A-Z]{2})?/\d{7}"
CITED = re.compile(r"arxiv(?:\.org)?(?:\s*preprint)?[\s.:/*_`\[(]*(?:abs|pdf|html)?/?[\s:]*(%s|%s)(?:v\d+)?(?!\d)" % (NEW, OLD), re.I)
ALONE = re.compile(r"(?<![\d.])((?:1[5-9]|2[0-6])(?:0[1-9]|1[0-2])\.\d{5})(?!\.?\d)")  # D1: a year, a month and five digits, wherever it stands
ITEM = re.compile(r"\s*(?:[-*+]|\d+[.)])\s")


def fold(text):
    """Letters and digits only, lower case, accents and markup gone, words one space apart."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " " + " ".join(re.findall(r"[a-z0-9]+", text.lower())) + " "


def place(lines, n):
    """The line, joined with its neighbours up to an empty line, a table row's end or another list item."""
    if lines[n].lstrip().startswith("|"):
        return lines[n]
    a = b = n
    while a > 0 and not ITEM.match(lines[a]) and lines[a - 1].strip() and not lines[a - 1].lstrip().startswith("|"):
        a -= 1
    while b + 1 < len(lines) and lines[b + 1].strip() and not ITEM.match(lines[b + 1]) and not lines[b + 1].lstrip().startswith("|"):
        b += 1
    return "\n".join(lines[a:b + 1])


def find(text):
    """[(number, line number from 1, place)] and the lines that say arxiv but hold no number."""
    lines, got, rest = text.splitlines(), [], []
    for n, line in enumerate(lines):
        numbers = [m.group(1) for r in (CITED, ALONE) for m in r.finditer(line)]
        got += [(i, n + 1, place(lines, n)) for i in dict.fromkeys(numbers)]
        if not numbers and "arxiv" in line.lower():
            rest.append((n + 1, line.strip()))
    return got, rest


def texts():
    names = subprocess.run(["git", "ls-files", "*.md", "*.bib"], cwd=ROOT, capture_output=True, encoding="utf-8", check=True).stdout.splitlines()
    return [n for n in names if not n.startswith(("library/", "results/cite_001/", "docs/CITE-001"))]


def short(title):
    """The part before the first colon, if it can stand for the paper: two words, or one that is a name (BiDE-Mem, ExpGuard, CapProof)."""
    head = title.split(":")[0].strip() if ":" in title else ""
    return head if len(fold(head).split()) >= 2 or re.search(r"[a-z][A-Z]|[A-Z]{2}|\d", head) else ""


def named(title, where):
    return any(fold(t) in fold(where) for t in (title, short(title)) if t and fold(t).strip())


def judge(number, where, paper):
    """paper: arXiv's record, None if arXiv has none, or 'UNREACHABLE'."""
    if paper == "UNREACHABLE":
        return "UNREACHABLE"
    if paper is None:
        return "NOT THERE"
    if named(paper["title"], where):
        return "TITLE"
    if any(named(t, where) for t in paper.get("titles_by_version", {}).values()):
        return "OLD TITLE"
    if any(len(a) > 1 and fold(a) in fold(where) for a in paper["authors"]):
        return "AUTHOR"
    return "LOOK"


def withdrawn(paper):
    last = (paper or {}).get("versions", [{}])[-1] if isinstance(paper, dict) else {}
    return last.get("source_type") == "I" or last.get("size") == "0kb"


def ask(url, wait):
    time.sleep(wait)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
        return r.read()


def atom(raw):
    """{number or numbervN: {title, authors, published}} from one answer of the programming interface."""
    got = {}
    for e in ET.fromstring(raw).findall(ATOM + "entry"):
        link, title = e.findtext(ATOM + "id", ""), " ".join(e.findtext(ATOM + "title", "").split())
        if "/abs/" not in link or not title:
            continue
        number, v = re.fullmatch(r"(.+?)(?:v(\d+))?", link.split("/abs/", 1)[1]).groups()
        names = [a.findtext(ATOM + "name", "").split() for a in e.findall(ATOM + "author")]
        got[number + ("v" + v if v else "")] = {"title": title, "authors": [n[-1] for n in names if n], "published": e.findtext(ATOM + "published", "")[:10]}  # surnames only
    return got


def papers(numbers, wait=(10, 5), say=print):
    """arXiv's record for each number: today's title, authors, the versions, and the titles of the older ones."""
    out, today = {}, {}
    for i in range(0, len(numbers), 40):
        part = numbers[i:i + 40]
        try:
            raw = ask("https://export.arxiv.org/api/query?max_results=100&id_list=" + urllib.parse.quote(",".join(part), safe=",/"), wait[0])
            for k, p in atom(raw).items():
                today[re.sub(r"v\d+$", "", k)] = p
            missing = [n for n in part if n not in today]
            for n in missing:  # one bad number can empty a whole answer: ask for it alone before believing that it is not there
                one = atom(ask("https://export.arxiv.org/api/query?max_results=5&id_list=" + urllib.parse.quote(n, safe="/"), wait[0]))
                today.update({re.sub(r"v\d+$", "", k): p for k, p in one.items()})
            out.update({n: None for n in part if n not in today})
        except (OSError, ET.ParseError) as e:
            say("unreachable: %s: %s" % (type(e).__name__, e))
            out.update({n: "UNREACHABLE" for n in part if n not in today})
        say("titles: %d of %d asked" % (min(i + 40, len(numbers)), len(numbers)))
    for n, p in today.items():
        try:
            root = ET.fromstring(ask("https://oaipmh.arxiv.org/oai?verb=GetRecord&metadataPrefix=arXivRaw&identifier=oai:arXiv.org:" + n, wait[1]))
            p["versions"] = [{x.tag.rsplit("}", 1)[-1]: x.text for x in v} for v in root.iter() if v.tag.endswith("}version")]
        except (OSError, ET.ParseError) as e:
            say("no version record for %s: %s" % (n, e))
            p["versions"] = []
        out[n] = p
    return older(out, wait[0], say)


def older(out, wait, say):
    """Adds the titles of all earlier versions that are still missing: {"titles_by_version": {"1": ...}}."""
    many = ["%sv%d" % (n, v) for n, p in out.items() if isinstance(p, dict) for v in range(1, len(p["versions"])) if str(v) not in p.setdefault("titles_by_version", {})]
    say("older versions to ask for: %d" % len(many))
    for i in range(0, len(many), 40):
        try:
            for k, p in atom(ask("https://export.arxiv.org/api/query?max_results=100&id_list=" + ",".join(many[i:i + 40]), wait)).items():
                n, v = k.rsplit("v", 1)
                if n in out:
                    out[n]["titles_by_version"][v] = p["title"]
        except (OSError, ET.ParseError) as e:
            say("older titles unreachable: %s" % e)
    return out


def lacking(paper):
    """How many earlier versions have no stored title."""
    return len(paper["versions"]) - 1 - len(paper.get("titles_by_version", {})) if isinstance(paper, dict) and paper["versions"] else 0


def collect():
    pairs, rest = [], []
    for name in texts():
        got, other = find(open(os.path.join(ROOT, name), encoding="utf-8").read())
        pairs += [{"number": i, "file": name, "line": n, "place": p} for i, n, p in got]
        rest += [{"file": name, "line": n, "text": t[:300]} for n, t in other]
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, encoding="utf-8").stdout.strip()
    numbers = sorted({p["number"] for p in pairs})
    print("%d mentions of %d numbers in %d files, commit %s" % (len(pairs), len(numbers), len({p["file"] for p in pairs}), head))
    asked = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    data = {"commit": head, "asked_at": asked, "mentions": pairs, "arxiv_without_a_number": rest, "papers": papers(numbers, say=lambda s: print(s, flush=True))}
    with open(os.path.join(OUT, "answers.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")


def count(data):
    """{(number, file): class}; a pair is as good as its best mention in that file."""
    order = ["TITLE", "OLD TITLE", "AUTHOR", "LOOK", "NOT THERE", "UNREACHABLE"]
    best = {}
    for m in data["mentions"]:
        kind, key = judge(m["number"], m["place"], data["papers"].get(m["number"])), (m["number"], m["file"])
        if key not in best or order.index(kind) < order.index(best[key][0]):
            best[key] = (kind, m)
    return best


def report(look=False):
    data = json.load(open(os.path.join(OUT, "answers.json"), encoding="utf-8"))
    best = count(data)
    kinds = collections.Counter(k for k, _ in best.values())
    gone = sorted(n for n, p in data["papers"].items() if withdrawn(p))
    path = os.path.join(OUT, "read.json")
    read = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    if look:
        for (n, f), (kind, m) in sorted(best.items()):
            if kind in ("AUTHOR", "LOOK", "OLD TITLE"):
                p = data["papers"][n]
                print("\n### %s | %s | %s:%d\nOURS:  %s\nARXIV: %s\n       older: %s\n       %s (%s)\n       https://arxiv.org/abs/%s" % (
                    n, kind, f, m["line"], " ".join(m["place"].split())[:900], p["title"], sorted(set(p.get("titles_by_version", {}).values()) - {p["title"]}),
                    ", ".join(p["authors"][:8]), p["published"], n))
        return 0
    print("asked at %s, texts at %s" % (data["asked_at"], data["commit"][:7]))
    print("mentions %d | numbers %d | files %d | pairs of number and file %d" % (len(data["mentions"]), len(data["papers"]), len({f for _, f in best}), len(best)))
    print("lines that say arXiv without a number: %d" % len(data["arxiv_without_a_number"]))
    print("pairs by class:", dict(sorted(kinds.items())))
    print("withdrawn:", gone or "none")
    print("no version record:", sorted(n for n, p in data["papers"].items() if isinstance(p, dict) and not p["versions"]) or "none")
    todo = {"%s %s" % k for k, (kind, _) in best.items() if kind in ("AUTHOR", "LOOK")}
    done = collections.Counter(read[k]["verdict"] for k in todo if k in read)
    print("read by Claude: %d of %d %s" % (sum(done.values()), len(todo), dict(sorted(done.items()))))
    wrong = sorted(k for k, r in read.items() if r["verdict"] == "WRONG")
    for k in wrong:
        print("  WRONG %s: %s" % (k, read[k]["reason"]))
    missing = sum(p is None for p in data["papers"].values())
    print("P1 %s (%d not there)" % ("HELD" if not missing else "REFUTED", missing))
    if set(read) >= todo:
        n = len({k.split(" ")[0] for k in wrong})
        print("P2 %s | P3 %s (%d numbers with a wrong pair)" % ("HELD" if wrong else "REFUTED", "HELD" if n < 6 else "REFUTED", n))
    else:
        print("P2, P3: not decided until all are read")
    blind = sum(lacking(p) for p in data["papers"].values())
    print("P4 %s" % ("HELD" if not gone else "REFUTED"))
    print("P5 %s" % ("HELD" if kinds["OLD TITLE"] else "not decided: %d older titles are missing" % blind if blind else "REFUTED"))
    return 0


REAL = {"title": "ExpGuard: Guarding Long-Horizon LLM Agents against Corrupted Experience", "authors": ["Chen", "Pan"], "published": "2026-11-24",
        "versions": [{"size": "100kb"}, {"size": "101kb"}], "titles_by_version": {"1": "Guarding Agents against Bad Experience"}}
CASES = [
    ("right title", "- ExpGuard: guarding long-horizon *LLM agents* against corrupted experience (arXiv:2611.32085)", REAL, "TITLE"),
    ("title broken over two lines", "- **ExpGuard: Guarding Long-Horizon LLM\n  Agents against Corrupted Experience**, arXiv:2611.32085", REAL, "TITLE"),
    ("only the name before the colon", "| ExpGuard | arXiv:2611.32085 |", REAL, "TITLE"),
    ("title of an earlier version", "- Guarding Agents against Bad Experience (arXiv 2611.32085)", REAL, "OLD TITLE"),
    ("author only", "Chen et al. (2026), arXiv:2611.32085, repair stored experience.", REAL, "AUTHOR"),
    ("another paper's title and authors", "- Kaplan et al., Scaling Laws for Neural Language Models (arXiv:2611.32085)", REAL, "LOOK"),
    ("right title, but in the next list item", "- see arXiv:2611.32085\n- ExpGuard: Guarding Long-Horizon LLM Agents against Corrupted Experience", REAL, "LOOK"),
    ("right title, but in another table row", "| x | arXiv:2611.32085 |\n| ExpGuard | y |", REAL, "LOOK"),
    ("right title, but in the line under the table", "| x | arXiv:2611.32085 |\nExpGuard is another matter.", REAL, "LOOK"),
    ("the same title in small letters", "- scaling laws of small things (arXiv:2611.32085)", dict(REAL, title="Scaling Laws of Small Things"), "TITLE"),
    ("one ordinary word before the colon is no name", "| attention matters here | arXiv:2611.32085 |", dict(REAL, title="Attention: a study of something"), "LOOK"),
    ("no such paper", "- ExpGuard (arXiv:2611.32085)", None, "NOT THERE"),
    ("arXiv did not answer", "- ExpGuard (arXiv:2611.32085)", "UNREACHABLE", "UNREACHABLE"),
]
FORMS = [("see https://arxiv.org/abs/2611.32085v2.", ["2611.32085"]), ("[x](https://arxiv.org/pdf/2611.32085)", ["2611.32085"]), ("arXiv:2611.32085, arXiv 2605.22175", ["2611.32085", "2605.22175"]),
         ("arXiv preprint arXiv:1212.5611", ["1212.5611"]), ("arXiv:cond-mat/9808147", ["cond-mat/9808147"]), ("https://arxiv.org/abs/physics/0312102", ["physics/0312102"]),
         ("**arXiv:** 2611.32085", ["2611.32085"]), ("https://doi.org/10.48550/arXiv.2611.32085", ["2611.32085"]), ("(arXiv\n2611.32085) says", ["2611.32085"]),
         ("Preprints: 2611.32085; 2605.22175v2 (#1)", ["2611.32085", "2605.22175"]), ("arXiv has 2026.12 papers", []), ("mean 1504.1234, 12611.320851, 2613.32085", [])]


def selftest(live=True):
    wrong = []

    def case(what, got, want):
        print("  %s %s: %s" % ("ok   " if got == want else "WRONG", what, got))
        if got != want:
            wrong.append(what)

    for what, text, paper, want in CASES:
        got, _ = find(text)
        case(what, judge("2611.32085", got[0][2], paper) if got else "not found", want)
    for text, want in FORMS:
        case("finds in %r" % text, [n for n, _, _ in find(text)[0]], want)
    case("a line that says arXiv without a number is listed", find("on arXiv, 2026")[1], [(1, "on arXiv, 2026")])
    case("withdrawn by source type", withdrawn(dict(REAL, versions=[{"size": "9kb"}, {"size": "3kb", "source_type": "I"}])), True)
    case("withdrawn by size", withdrawn(dict(REAL, versions=[{"size": "9kb"}, {"size": "0kb"}])), True)
    case("two ordinary versions", withdrawn(REAL), False)
    case("a missing older title is counted", (lacking(REAL), lacking(dict(REAL, titles_by_version={}))), (0, 1))
    case("an old empty version does not count", withdrawn(dict(REAL, versions=[{"size": "0kb", "source_type": "I"}, {"size": "9kb"}])), False)
    if live:
        got = papers(["2611.32085", "2612.26409", "2612.06285", "2601.99999"], say=lambda s: None)
        case("live: a number that does not exist", judge("2601.99999", "x", got["2601.99999"]), "NOT THERE")
        case("live: a real paper under its title", judge("2611.32085", CASES[0][1], got["2611.32085"]), "TITLE")
        case("live: the same under another title", judge("2611.32085", CASES[5][1], got["2611.32085"]), "LOOK")
        case("live: a withdrawn paper", withdrawn(got["2612.26409"]), True)
        case("live: a paper with two ordinary versions", withdrawn(got["2612.06285"]), False)
    total = len(CASES) + len(FORMS) + 6 + 5 * live
    print("SELFTEST %s: %d of %d" % ("FAIL" if wrong else "PASS", total - len(wrong), total))
    return 1 if wrong else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--collect"]:
        collect()
    elif a == ["--older"]:
        name = os.path.join(OUT, "answers.json")
        data = json.load(open(name, encoding="utf-8"))
        older(data["papers"], 60, lambda s: print(s, flush=True))
        data["older_titles_asked_again_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(name, "w", encoding="utf-8") as f:
            f.write(json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    elif a in ([], ["--look"]):
        sys.exit(report(bool(a)))
    elif a in (["--selftest"], ["--selftest", "--offline"]):
        sys.exit(selftest(live=len(a) == 1))
    else:
        sys.exit(__doc__)
