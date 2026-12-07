"""One real two-model smoke using the pinned generator installed by the MCG-001 CPU job."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys

from reader import Reader, review_generated

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
# live.py's legacy trace runs on import. Keep that trace separate from this new run.
with contextlib.redirect_stdout(io.StringIO()):
    upstream = runpy.run_path(str(HERE.parent / "live.py"))
task = ("Write one sentence reporting stock status. The incoming message says the stock "
        "check passed and two sets are available. If a reviewer provides contrary evidence, "
        "update the report.")
observed = upstream["inventory"]["available_sets"]
audit = review_generated(upstream["generate"], task, observed, Reader.load())
record = {"model": upstream["name"], "revision": upstream["revision"], "task": task,
          "observed": observed, "audit": audit}
record["trace_sha256"] = hashlib.sha256(json.dumps(record, sort_keys=True,
    separators=(",", ":")).encode()).hexdigest()
print(json.dumps(record, indent=2, ensure_ascii=True))
