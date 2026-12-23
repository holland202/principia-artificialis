#!/usr/bin/env python3
"""PA-COVERUP-001: writes the registered inputs, without expected values, so that someone can test their own version of C and W.

  python experiments/pa_coverup_001/export_cases.py --sv PATH_TO_SOVEREIGN_VERITAS

Writes cases_export.json beside this file. Each row has the reloaded events, the ledger's digests and the witness feed.
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

from harness import END, SESSION, Stores, content_inputs, ladder_inputs, run_stores

ap = argparse.ArgumentParser()
ap.add_argument("--sv", required=True)
with tempfile.TemporaryDirectory(dir=Path.home()) as tmp:
    _, loaded = run_stores(Stores(ap.parse_args().sv), Path(tmp))
rows = {**content_inputs(loaded), **ladder_inputs(loaded)}
out = {"audit": {"session": SESSION, "start": 0, "end": END},
       "rows": {k: {"events": e, "digests": d, "feed": f} for k, (e, d, f) in rows.items()}}
path = Path(__file__).resolve().parent / "cases_export.json"
path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
print(f"{len(rows)} rows written to {path.name}")
sys.exit(0)
