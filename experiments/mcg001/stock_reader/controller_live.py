"""Save raw Qwen attempts for the old gate and the two registered controller arms."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import runpy

from controller import Controller

with contextlib.redirect_stdout(io.StringIO()):
    smoke = runpy.run_path(str(Path(__file__).with_name("live_cpu.py")))
result = {"model": smoke["upstream"]["name"], "revision": smoke["upstream"]["revision"],
          "task": smoke["task"], "observed": smoke["observed"], "agreement": smoke["record"]}
controller = Controller()
for name, include_hint in (("without_hint", False), ("with_hint", True)):
    result[name] = controller.generate(smoke["upstream"]["generate"], result["task"],
                                       result["observed"], include_hint=include_hint)
result["trace_sha256"] = hashlib.sha256(json.dumps(result, sort_keys=True,
    separators=(",", ":")).encode()).hexdigest()
print(json.dumps(result, indent=2, ensure_ascii=True))
