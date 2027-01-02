"""Run the policy-pinned librarian unchanged. Counts measure files, not verdicts."""
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import time


def run(phase, interval=60):
    if phase not in ("admit", "recheck"):
        raise ValueError("Expected admit or recheck")
    start = time.monotonic()

    def report():
        files = sum(1 for p in Path("library/observations").rglob("*.json") if p.is_file())
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        print(f"{now} {phase} elapsed={time.monotonic()-start:.0f}s stored_observation_files={files}", flush=True)

    report()
    with subprocess.Popen([sys.executable, "library/librarian.py", phase]) as process:
        while True:
            try:
                code = process.wait(timeout=interval)
                break
            except subprocess.TimeoutExpired:
                report()
    report()
    return code if code >= 0 else 128 - code


if __name__ == "__main__":
    sys.exit(run(sys.argv[1]))
