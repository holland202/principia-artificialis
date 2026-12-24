"""note089, the count before anything is registered (C-FEAS): what happened to the library's papers since they were admitted?

  python scripts/note089_count.py            asks arXiv's API: the newest version of every paper, then the older versions of those that have any
  python scripts/note089_count.py --saved    the same table from results/note089/count.json, no network
  python scripts/note089_count.py --withdrawn    can the word "withdrawn" in a comment tell a withdrawn paper? One request
  python scripts/note089_count.py --harvest ID.. what arXiv's harvesting interface says about the versions of these papers

It only counts. It judges nothing, and it writes nothing into the library. arXiv's metadata is CC0.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction.
"""
import collections
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
import librarian as L  # noqa: E402

SAVED = os.path.join(ROOT, "results", "note089", "count.json")
ARX = "{http://arxiv.org/schemas/atom}"
API = "https://export.arxiv.org/api/query?max_results=100&id_list="


def ask(ids):
    raw = urllib.request.urlopen(urllib.request.Request(API + ",".join(ids), headers={"User-Agent": L.UA}), timeout=60).read()
    time.sleep(10)
    out = []
    for e in ET.fromstring(raw).findall(L.ATOM + "entry"):
        base, _, v = e.find(L.ATOM + "id").text.strip().rsplit("/abs/", 1)[-1].rpartition("v")
        comment = e.find(ARX + "comment")
        out.append({"id": base, "v": int(v), "title": L.norm(e.find(L.ATOM + "title").text), "at": e.find(L.ATOM + "updated").text,
                    "says_withdrawn": comment is not None and "withdrawn" in (comment.text or "").lower()})
    return out, {"ids": len(ids), "got": len(out), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def papers(event):
    """The papers admitted (ADMIT) or turned away and not planted (REJECT), in the ledger's order: (arXiv id, the library's title)."""
    ev, seen = L.read_ledger(), {}
    q = {e["id"]: e["entry"] for e in ev if e["event"] == "QUARANTINE"}
    for e in ev:
        if e["event"] == event and q[e["id"]]["kind"] == "paper" and not q[e["id"]].get("planted"):
            seen.setdefault(e["id"], (q[e["id"]]["source"]["ref"].split(":", 1)[1], q[e["id"]]["check"]["equals"]))
    return list(seen.values())


def withdrawn():
    """Of the newest 100 computer-science papers with that word in their comment. Only counts are printed: the comments are the authors' own words."""
    raw = urllib.request.urlopen(urllib.request.Request("https://export.arxiv.org/api/query?search_query=co:withdrawn+AND+cat:cs.*&max_results=100&sortBy=submittedDate&sortOrder=descending",
                                                        headers={"User-Agent": L.UA}), timeout=60).read()
    es = ET.fromstring(raw).findall(L.ATOM + "entry")
    says = [L.norm(e.find(ARX + "comment").text).lower() for e in es]
    print("asked at %s: %d papers whose comment says withdrawn" % (L.iso(L.utc_now()), len(es)))
    print("with a PDF link all the same: %d" % sum(any(x.get("title") == "pdf" for x in e.findall(L.ATOM + "link")) for e in es))
    print("where the word is about something else (withdrawn from a venue, previously withdrawn): %d" % sum(bool(re.search(r"withdrawn from|previously withdrawn", c)) for c in says))


def harvest(ids):
    for i in ids:
        raw = urllib.request.urlopen(urllib.request.Request("https://oaipmh.arxiv.org/oai?verb=GetRecord&metadataPrefix=arXivRaw&identifier=oai:arXiv.org:" + i, headers={"User-Agent": L.UA}), timeout=60).read()
        versions = [{x.tag.rsplit("}", 1)[-1]: x.text for x in v if not x.tag.endswith("}date")} for v in ET.fromstring(raw).iter() if v.tag.endswith("}version")]
        print("asked at %s: arXiv:%s: %s" % (L.iso(L.utc_now()), i, "; ".join("v%d %s" % (n + 1, v) for n, v in enumerate(versions))))
        time.sleep(10)


def live():
    ids, calls, newest = [p[0] for p in papers("ADMIT") + papers("REJECT")], [], []
    for i in range(0, len(ids), 50):
        got, call = ask(ids[i:i + 50])
        newest += got
        calls.append(call)
    many = [n for n in newest if n["v"] > 1]
    wanted, older = ["%sv%d" % (n["id"], k) for n in many for k in range(1, n["v"])], []
    for i in range(0, len(wanted), 50):
        got, call = ask(wanted[i:i + 50])
        older += got
        calls.append(call)
    with open(SAVED, "w", encoding="utf-8") as f:
        json.dump({"asked_at": L.iso(L.utc_now()), "calls": calls, "newest": newest, "older": older}, f, ensure_ascii=False, indent=0, sort_keys=True)
        f.write("\n")


def table():
    d = json.load(open(SAVED, encoding="utf-8"))
    shelf, newest, titles = papers("ADMIT"), {n["id"]: n for n in d["newest"]}, collections.defaultdict(dict)
    for n in d["newest"] + d["older"]:
        titles[n["id"]][n["v"]] = n["title"]
    held = lambda i, title: ", ".join("v%d" % k for k in sorted(titles[i]) if titles[i][k] == title) or "NO VERSION"  # noqa: E731
    print("asked at %s, %d requests; %d admitted papers, %d answered" % (d["asked_at"], len(d["calls"]), len(shelf), sum(i in newest for i, _ in shelf)))
    print("newest version: %s" % dict(sorted(collections.Counter(newest[i]["v"] for i, _ in shelf).items())))
    print("with a comment that says withdrawn: %d" % sum(newest[i]["says_withdrawn"] for i, _ in shelf))
    many = [i for i, _ in shelf if newest[i]["v"] > 1]
    print("with more than one version: %d; their older versions: %d, answered: %d" % (len(many), sum(newest[i]["v"] - 1 for i in many), sum(n["id"] in many for n in d["older"])))
    changed = [(i, t) for i, t in shelf if newest[i]["title"] != t]
    print("title today is not the library's: %d" % len(changed))
    for i, t in changed:
        print("  arXiv:%s, v%d today; the library's title is that of %s\n     library: %s\n     today:   %s" % (i, newest[i]["v"], held(i, t), t, newest[i]["title"]))
    print("today's title is the library's, but a version before it had another: %d" % sum(newest[i]["title"] == t and set(titles[i].values()) != {t} for i, t in shelf))
    for i, t in papers("REJECT"):
        print("turned away, not planted: arXiv:%s, v%d today; the library's title is that of %s\n     library: %s" % (i, newest[i]["v"], held(i, t), t))


if __name__ == "__main__":
    if "--withdrawn" in sys.argv:
        sys.exit(withdrawn())
    if "--harvest" in sys.argv:
        sys.exit(harvest(sys.argv[sys.argv.index("--harvest") + 1:]))
    if "--saved" not in sys.argv:
        live()
    table()
