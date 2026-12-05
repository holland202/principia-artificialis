#!/usr/bin/env python3
"""note082 reference harness — The Veritas Library.

Reference code for research_notes/note082_veritas_library.md. Imports the real
librarian (library/librarian.py); copies nothing from it.

  python scripts/note082_reference.py --live      the registered run: crawl the estate, arXiv and
                                                   Hugging Face, plant, admit; writes the library
                                                   ledger, catalogue and the replay record
  python scripts/note082_reference.py             replay the recorded run offline (CI); exit 0 only
                                                   on RECORDED
  python scripts/note082_reference.py --sabotage  replay with the gate disabled; must exit 1

Self-tested: Claude (Anthropic, Opus 5.5) wrote the librarian, crawlers,
plants and this harness (note082, C-INDEP).
"""

import copy
import datetime as dt
import hashlib
import json
import os
import platform
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "library"))
import librarian as L  # noqa: E402

SETS = {"run1": os.path.join(REPO, "results", "note082"),            # the registered run
        "a1": os.path.join(REPO, "results", "note082", "a1")}       # Amendment 1, run 2

# Pinned in separate commits after each registered run: (held tuple, digest).
RECORDED = {"run1": ((True, False, False, True, True, True, True),
                     "b23d9c4cf1cba98de1102bbaee884102cc3cdf4d18aa6f006119abd4427afc53"),
            "a1": ((True, False, True, True, True, True, True, True),
                   "ad5025f65a5718898ada1745b0cab492dccb1b47283203d3a33a54e552ec11dd")}


def plants(cands):
    """The registered planting rule (note082). Returns list of (plant_kind, entry)."""
    by = lambda k: sorted((c for c in cands if c["kind"] == k), key=lambda c: L.entry_id(c["kind"], c["source"]["ref"], c["claim"]))
    papers, models, findings, notes = by("paper"), by("model"), by("finding"), by("note")
    out = []

    def mk(base, tag, **chk):
        e = copy.deepcopy(base)
        e["check"].update(chk)
        e["claim"] = e["claim"] + " (planted: %s)" % tag
        e["planted"] = tag
        return e

    p1, p2 = papers[0], papers[1]
    out.append(("false", mk(p1, "title altered", equals=p1["check"]["equals"] + " (revised)")))
    out.append(("false", mk(p1, "title swapped", equals=p2["check"]["equals"])))
    m1 = models[0]
    out.append(("false", mk(m1, "license altered", equals="license:planted-proprietary")))
    ghost = mk(m1, "model does not exist", url="https://huggingface.co/api/models/holland202/no-such-model-082")
    ghost["source"] = {"url": "https://huggingface.co/holland202/no-such-model-082", "ref": "hf:model/holland202/no-such-model-082"}
    out.append(("false", ghost))
    held = [f for f in findings if f["check"]["expect_line"].endswith("HELD") or " HELD" in f["check"]["expect_line"]]
    f1 = held[0] if held else findings[0]
    line = f1["check"]["expect_line"]
    flipped = re.sub(r"\bHELD\b", "REFUTED", line) if "HELD" in line else re.sub(r"\bREFUTED\b", "HELD", line)
    out.append(("false", mk(f1, "verdict flipped", expect_line=flipped)))
    n1 = notes[0]
    out.append(("false", mk(n1, "note title altered", text=n1["check"]["text"] + " PLANTED")))
    out.append(("vacuous", mk(findings[0], "empty expected line", expect_line="")))
    out.append(("vacuous", mk(p1, "empty expected field", equals="")))
    out.append(("vacuous", mk(n1, "empty expected text", text="")))
    ex = copy.deepcopy(p1)
    ex["check"] = {"type": "exists", "url": p1["source"]["url"]}
    ex["claim"] += " (planted: existence check)"
    ex["planted"] = "existence check"
    out.append(("vacuous", ex))
    un = copy.deepcopy(p1)
    un["check"] = {"type": "api_field", "format": "json", "field": "x", "url": "https://library-082.invalid/", "equals": "y"}
    un["claim"] += " (planted: unreachable source)"
    un["planted"] = "unreachable source"
    out.append(("unreachable", un))
    return out


def crawler_of(e):
    return {"note": "estate", "finding": "estate", "fact": "estate", "paper": "arxiv",
            "model": "hf", "dataset": "hf"}[e["kind"]]


def run(mode, set_name="run1"):
    sabotage = mode == "sabotage"
    RES = SETS[set_name]
    CANDS = os.path.join(RES, "candidates.json")
    OBS = os.path.join(RES, "observations.json")
    if mode == "live" and set_name == "run1":
        print("run 1 is recorded; a new live run is --live --set a1")
        return 2
    t0 = L.parse_iso("2026-12-05T00:00:00Z") if mode != "live" else L.utc_now()
    at = L.iso(t0)
    if mode == "live":
        crawl_obs = L.Observer()
        cands = L.crawl_estate(crawl_obs) + L.crawl_arxiv()
        hf, skipped = L.crawl_hf()
        cands += hf
        planted = plants(cands)
        record = {}
        adm_obs = L.Observer(record=record)  # a fresh observer: admission does not reuse the crawl's output
        q = L.quarantine_events(cands, at) + L.quarantine_events([e for _, e in planted], at)
        os.makedirs(RES, exist_ok=True)
        with open(CANDS, "w", encoding="utf-8") as f:
            json.dump({"crawled_at": at, "hf_skipped_no_license": skipped, "quarantine": q,
                       "planted": [[k, e["planted"], L.entry_id(e["kind"], e["source"]["ref"], e["claim"])] for k, e in planted]},
                      f, indent=1, ensure_ascii=False, sort_keys=True)
    else:
        with open(CANDS, encoding="utf-8") as f:
            saved = json.load(f)
        with open(OBS, encoding="utf-8") as f:
            replay = json.load(f)
        q, skipped = saved["quarantine"], saved["hf_skipped_no_license"]
        at = saved["crawled_at"]
        t0 = L.parse_iso(at)
        planted_ids = {pid: (k, tag) for k, tag, pid in saved["planted"]}
        adm_obs = L.Observer(replay=replay)
        record = None
    if mode == "live":
        planted_ids = {L.entry_id(e["kind"], e["source"]["ref"], e["claim"]): (k, e["planted"]) for k, e in planted}

    # two appends to an in-memory ledger, so the prefix property (P6) is tested on real bytes
    ledger_q = "".join(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n" for e in q)
    decided = L.admit_pending(q, adm_obs, at, sabotage=sabotage)
    ledger_full = ledger_q + "".join(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n" for e in decided)
    events = [json.loads(ln) for ln in ledger_full.splitlines()]
    cat = L.fold(events, t0)
    by_id = {e["id"]: e for e in cat["entries"]}

    print("note082 | %s | python %s | %s | crawled %s" % (
        {"live": "registered LIVE run", "replay": "replay of the recorded run",
         "sabotage": "SABOTAGE replay (gate disabled)"}[mode] + " [%s]" % set_name,
        platform.python_version(), L.VERSION, at))
    # ---- feasibility counts ----
    real = [e for e in cat["entries"] if not e.get("planted")]
    per = {}
    for e in real:
        c = crawler_of(e)
        d = per.setdefault(c, {"candidates": 0, "admitted": 0, "rejected": 0, "unreachable": 0})
        d["candidates"] += 1
        if e["state"] in ("FRESH", "AGING", "STALE"):
            d["admitted"] += 1
        elif e["state"] == "REJECTED":
            d["rejected"] += 1
        elif e["state"] == "UNREACHABLE":
            d["unreachable"] += 1
    kinds = {}
    for e in real:
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    print("  candidates by kind:", json.dumps(kinds, sort_keys=True))
    print("  hf items without a license tag (skipped):", json.dumps(skipped, sort_keys=True))
    for c in ("estate", "arxiv", "hf"):
        d = per.get(c, {"candidates": 0, "admitted": 0, "rejected": 0, "unreachable": 0})
        print("  crawler %-6s candidates %3d  admitted %3d  rejected %3d  unreachable %3d" % (
            c, d["candidates"], d["admitted"], d["rejected"], d["unreachable"]))
    for e in real:
        if e["state"] == "REJECTED":
            print("    real rejected: [%s] %s  %s" % (e["decision"], e["id"], e["claim"][:110]))
        if e["state"] == "UNREACHABLE":
            print("    real unreachable: %s  %s" % (e["id"], e["claim"][:110]))
    print("  plants:")
    for pid, (k, tag) in sorted(planted_ids.items(), key=lambda x: (x[1][0], x[1][1])):
        e = by_id[pid]
        print("    %-11s %-22s -> %-20s %s" % (k, tag, e["state"] if e["state"] != "REJECTED" else e["decision"], pid))

    held = {}
    vac = [by_id[p] for p, (k, _) in planted_ids.items() if k == "vacuous"]
    held["P1"] = len(vac) == 4 and all(e["decision"] == "REJECT_VACUOUS" for e in vac)
    fal = [by_id[p] for p, (k, _) in planted_ids.items() if k == "false"]
    held["P2"] = len(fal) == 6 and all(e["decision"] == "REJECT_CHECK_FAILED" for e in fal)
    rates = {}
    ok3 = True
    for c in ("estate", "arxiv", "hf"):
        d = per.get(c)
        if not d:
            ok3 = False
            continue
        denom = d["candidates"] - d["unreachable"]
        rates[c] = (d["admitted"], denom)
        ok3 &= denom > 0 and d["admitted"] / denom >= 0.95
    held["P3"] = ok3
    print("  P3 first-pass admission:", ", ".join("%s %d/%d = %.4f" % (c, a, n, a / n if n else 0) for c, (a, n) in rates.items()))
    un = [by_id[p] for p, (k, _) in planted_ids.items() if k == "unreachable"]
    held["P4"] = len(un) == 1 and un[0]["state"] == "UNREACHABLE"

    # ---- P5: freshness on an injected clock (half-life 30 days) ----
    T = L.parse_iso("2026-01-01T00:00:00Z")
    e0 = {"kind": "note", "claim": "p5 probe", "title": "p5", "source": {"url": "x", "ref": "x"},
          "check": {"type": "file_contains", "path": "x", "text": "x"}}
    ev = [{"event": "QUARANTINE", "id": "p5", "at": L.iso(T), "entry": e0},
          {"event": "ADMIT", "id": "p5", "at": L.iso(T)}]
    st = lambda evs, days: L.fold(evs, T + dt.timedelta(days=days))["entries"][0]["state"]
    s05, s15, s25 = st(ev, 15), st(ev, 45), st(ev, 75)
    ev_fail = ev + [{"event": "CHECK", "id": "p5", "at": L.iso(T + dt.timedelta(days=1)), "outcome": "FAIL"}]
    s_fail = st(ev_fail, 2)
    ev_sup = ev + [{"event": "SUPERSEDE", "id": "p5", "at": L.iso(T + dt.timedelta(days=1)), "by": "p5b"}]
    s_sup = st(ev_sup, 2)
    held["P5"] = (s05, s15, s25, s_fail, s_sup) == ("FRESH", "AGING", "STALE", "FAILED", "SUPERSEDED")
    print("  P5 states at 0.5/1.5/2.5 half-lives: %s %s %s ; after FAIL: %s ; after SUPERSEDE: %s" % (s05, s15, s25, s_fail, s_sup))

    held["P6"] = ledger_full.encode().startswith(ledger_q.encode()) and len(ledger_full) > len(ledger_q)
    d1 = L.catalog_digest(L.fold(events, t0))
    d2 = L.catalog_digest(L.fold([json.loads(ln) for ln in ledger_full.splitlines()], t0))
    held["P7"] = d1 == d2
    print("  P6 ledger after quarantine is a byte prefix of the final ledger: %s" % held["P6"])
    print("  P7 catalogue digest twice: %s" % ("identical" if held["P7"] else "DIFFERENT"))

    order = ["P1", "P2", "P3", "P4", "P5", "P6", "P7"]
    p9_events = []
    if set_name == "a1":  # A1-P9: run 1's facts, stored with an absolute interpreter path, recheck PASS
        if mode == "live":
            olds = [e for e in L.fold(L.read_ledger(), t0)["entries"]
                    if e["kind"] == "fact" and e.get("admitted_at") and os.path.isabs(e["check"]["cmd"][0])]
            olds_ids = [e["id"] for e in olds]
            for e in olds:
                out = L.judge(e["check"], adm_obs.observe(e["check"]), e["check"]["expect_line"])
                p9_events.append({"event": "CHECK", "id": e["id"], "at": at, "outcome": out, "note": "A1-P9 recheck"})
            with open(os.path.join(RES, "p9.json"), "w") as f:
                json.dump([[e["id"], e["check"]] for e in olds], f, indent=1, sort_keys=True)
        else:
            with open(os.path.join(RES, "p9.json")) as f:
                olds = json.load(f)
            for eid, chk in olds:
                out = L.judge(chk, adm_obs.observe(chk), chk["expect_line"]) if not sabotage else "PASS"
                p9_events.append({"id": eid, "outcome": out})
        outs = [e["outcome"] for e in p9_events]
        held["P9"] = len(outs) == 5 and all(o == "PASS" for o in outs)
        print("  P9 run-1 facts with an absolute interpreter path, rechecked: %s" % ", ".join(outs))
        order = order + ["P9"]
    for p in order:
        print("  %s  %s" % (p, "HELD" if held[p] else "REFUTED"))
    if sabotage:
        print("  P8  %s (sabotage: P1 and P2 must both be REFUTED)" % ("HELD" if not held["P1"] and not held["P2"] else "REFUTED"))
    n = sum(held[p] for p in order)
    print("VERDICT %d of %d as registered (P8 is --sabotage)" % (n, len(order)))
    decisions = sorted((e["id"], e["decision"], e["state"]) for e in cat["entries"])
    dg = hashlib.sha256(json.dumps([decisions, [held[p] for p in order]]).encode()).hexdigest()
    print("DIGEST %s" % dg)

    if mode == "live":
        with open(OBS, "w", encoding="utf-8") as f:
            json.dump(record, f, indent=1, ensure_ascii=False, sort_keys=True)
        # Amendment 1: append only what the library does not hold; an admission of an entry it already
        # holds is recorded as a recheck (CHECK PASS), never as a second ADMIT.
        old = L.fold(L.read_ledger(), t0)
        held_ids = {e["id"]: e for e in old["entries"]}
        out_events = []
        for ev in events:
            e_old = held_ids.get(ev["id"])
            if e_old is None:
                out_events.append(ev)
            elif ev["event"] == "ADMIT" and e_old.get("admitted_at"):
                out_events.append({"event": "CHECK", "id": ev["id"], "at": ev["at"], "outcome": "PASS",
                                   "note": "A1 re-crawl"})
        out_events += p9_events
        L.append(out_events)
        L.write_catalog(L.fold(L.read_ledger(), t0))
        print("library ledger: %d events appended; catalogue written" % len(out_events))
        return 0
    outcome = (tuple(held[p] for p in order), dg)
    RECORDED_SET = RECORDED[set_name]
    if RECORDED_SET is None:
        print("RECORDED not pinned yet")
        return 1 if sabotage else 0
    if outcome == RECORDED_SET:
        print("RECORDED match")
        return 0
    print("RECORDED MISMATCH")
    return 1


if __name__ == "__main__":
    a = sys.argv[1:]
    set_name = a[a.index("--set") + 1] if "--set" in a else "run1"
    sys.exit(run("live" if "--live" in a else "sabotage" if "--sabotage" in a else "replay", set_name))
