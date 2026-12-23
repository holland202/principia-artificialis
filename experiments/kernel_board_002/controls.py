"""Post-run checks. Only mutate a temporary copy of our own comparison code."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MUTATIONS = (
    ('c["C"] > c["S"]', 'c["C"] >= c["S"]'),
    ('c["C"] > c["P"]', 'c["C"] >= c["P"]'),
    ('c["CH"] >= c["SH"]', 'c["CH"] > c["SH"]'),
    ('c["prefix"] == 200', 'True'),
    ('c["R"] == 0', 'True'),
    ('len(tiles) == 18', 'True'),
    ('set(cells) == set(CELLS)', 'True'),
    ('data.keys() == EXPECTED', 'True'),
    ('item["role"] != role', 'False'),
    ('hashlib.sha256((base / name).read_bytes()).hexdigest() == expected', 'True'),
    ('(outcomes, digest) != recorded', 'outcomes != recorded[0]'),
    ('(outcomes, digest) != recorded', 'digest != recorded[1]'),
)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        here = Path(tmp) / "experiments" / "kernel_board_002"
        here.mkdir(parents=True)
        parent = HERE.parent / "kernel_board_001"
        for rel in ("pilot.py", "timings.csv", "repeat2/timings.csv",
                    "repeat3/timings.csv", "repeat4/timings.csv"):
            dst = here.parent / parent.name / rel
            dst.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(parent / rel, dst)
        shutil.copyfile(HERE / "test_compare.py", here / "test_compare.py")
        original = (HERE / "compare.py").read_text()
        def check(source):
            (here / "compare.py").write_text(source)
            result = subprocess.run([sys.executable, "-B", "-m", "unittest", "test_compare"],
                                    cwd=here, capture_output=True, text=True, timeout=30)
            if "Ran 6 tests" not in result.stderr:
                raise RuntimeError(result.stderr)
            return result.returncode
        if check(original) != 0:
            raise RuntimeError("unchanged tests failed")
        print("unchanged tests exit 0")
        killed = 0
        for old, new in MUTATIONS:
            if old not in original:
                raise ValueError(old)
            observed = check(original.replace(old, new))
            print(old, "=>", new, "exit", observed)
            killed += observed == 1
        print("mutations caught", killed, "of", len(MUTATIONS))
        return int(killed != len(MUTATIONS))


if __name__ == "__main__":
    sys.exit(main())
