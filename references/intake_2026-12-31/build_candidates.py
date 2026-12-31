#!/usr/bin/env python3
"""Builds candidates.json for `python library/librarian.py ingest` from the lists in sources/ and the result pages in this repository.

    python references/intake_2026-12-31/build_candidates.py

Standard library only, no network. It decides nothing: every candidate still has to pass the librarian's door, which asks the source itself.
Provenance: Claude (Anthropic, Opus 5.6) at Chad Edward Holland's direction, 2026-12-31 -> human validation: not performed."""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
BLOB = "https://github.com/holland202/principia-artificialis/blob/main/"


def load(name):
    with open(os.path.join(HERE, "sources", name), encoding="utf-8") as f:
        return json.load(f)


def papers():
    for x, p in sorted(load("arxiv.json").items()):
        yield {"kind": "paper", "claim": "arXiv:%s is titled “%s”." % (x, p["title"]), "title": p["title"],
               "meta": {"first_author": p["first_author"], "published": p["published"], "why": p["why"]},
               "source": {"url": "https://arxiv.org/abs/" + x, "ref": "arXiv:" + x},
               "source_label": "PREPRINT SERVER (peer review not checked)",
               "check": {"type": "api_field", "format": "atom", "field": "entry/title",
                         "url": "https://export.arxiv.org/api/query?id_list=" + x, "equals": p["title"]}}


def references():
    with open(os.path.join(HERE, "sources", "crossref.tsv"), encoding="utf-8") as f:
        rows = [ln.rstrip("\n").split("\t") for ln in f if ln.strip()]
    for doi, title, topic in rows:
        url = "https://api.crossref.org/works/" + doi
        yield {"kind": "reference", "claim": "Crossref lists ‘%s’ as a title for DOI %s." % (title, doi), "title": title,
               "meta": {"topic": topic}, "source": {"url": url, "ref": doi}, "source_label": "Crossref bibliographic metadata",
               "check": {"type": "api_field", "format": "json", "field": "message.title", "url": url, "equals": title}}


def hub():
    for r in load("huggingface.json"):
        kind, hid = r["kind"], r["id"]
        page = "https://huggingface.co/%s%s" % ("datasets/" if kind == "dataset" else "", hid)
        base = {"kind": kind, "title": hid, "meta": {"task": r["task"]}, "source": {"url": page, "ref": "hf:%s/%s" % (kind, hid)},
                "source_label": "SELF-DECLARED by the uploader"}
        api = "https://huggingface.co/api/%ss/%s" % (kind, hid)
        if r["license"]:
            yield dict(base, claim="Hugging Face %s %s declares the license tag “%s”." % (kind, hid, r["license"]),
                       check={"type": "api_field", "format": "json", "field": "tags", "url": api, "equals": r["license"]})
        if r["parameters"]:
            yield dict(base, claim="Hugging Face counts {:,} parameters in the safetensors files of model {}.".format(r["parameters"], hid),
                       title="%s, size" % hid, source_label="COUNTED by Hugging Face from the files' headers",
                       check={"type": "api_field", "format": "json", "field": "safetensors.total", "url": api, "equals": str(r["parameters"])})


def records():
    """What other public repositories of the project say about their own claims and runs, failures included."""
    for r in load("records.json"):
        yield {"kind": "fact", "claim": r["claim"], "title": r["title"],
               "source": {"url": "https://github.com/%s/blob/main/%s" % (r["repo"], r["path"]), "ref": "github:%s/%s" % (r["repo"], r["path"])},
               "source_label": "SELF-REPORTED. The check shows that the repository says this, not that it is true",
               "check": {"type": "api_field", "format": "json", "field": r["field"],
                         "url": "https://raw.githubusercontent.com/%s/main/%s" % (r["repo"], r["path"]), "equals": r["equals"]}}


def programs():
    for r in load("programs.json"):
        rel, ln = r["script"], r["line"]
        m = re.match(r"(P\d+[a-z]?)\s+(HELD|REFUTED)\b", ln)
        yield {"kind": "finding" if m else "fact",
               "claim": "Running %s prints “%s”." % (rel, ln), "title": "%s %s" % (r["study"], "%s %s" % m.groups() if m else ln.split(" as ")[0].lower()),
               "source": {"url": BLOB + rel, "ref": rel}, "source_label": "SELF-TESTED",
               "check": {"type": "reproduce", "cmd": ["python", rel], "expect_line": ln}}


def headline(text):
    """The status line's bold part, one line, for the label."""
    m = re.search(r"^\*\*Status:?\*?\*?:?\s*(.+)$", text, re.M)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", m.group(1)).replace("*", "").strip() if m else ""
    return s if len(s) <= 180 else s[:177].rsplit(" ", 1)[0] + " ..."


def result_pages():
    p = subprocess.run(["git", "ls-files", "*.md"], cwd=REPO, capture_output=True, text=True, check=True)
    for rel in sorted(f for f in p.stdout.split("\n") if re.search(r"RESULTS[^/]*\.md$", f)):
        with open(os.path.join(REPO, rel), encoding="utf-8") as f:
            text = f.read()
        m = re.search(r"^# (.+)$", text, re.M)
        if not m or "`" in m.group(1):
            continue
        title = m.group(1).strip()
        yield {"kind": "note", "claim": "The result page %s is titled “%s”." % (rel, title), "title": title,
               "source": {"url": BLOB + rel, "ref": rel}, "source_label": headline(text) or "RESULT PAGE, no status line",
               "check": {"type": "file_contains", "path": rel, "text": "# " + title}}


def main():
    out = []
    for part in (papers, references, hub, records, programs, result_pages):
        got = list(part())
        print("%-13s %d" % (part.__name__, len(got)))
        out += got
    with open(os.path.join(HERE, "candidates.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print("%-13s %d" % ("candidates", len(out)))


if __name__ == "__main__":
    main()
