"""Test committed transcript pins using an explicit fake Lean, not a proof replay."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
FAKE="""#!/bin/sh
if [ "$1" = "--version" ]; then
 echo 'Lean (version 4.37.1, x86_64-unknown-linux-gnu, commit 6be762c4573d467cf3159beda61a8e74cc269a36, Release)'
 exit 0
fi
if [ "$2" = "FW001_false.lean" ]; then
 echo 'fixture crash'
 exit 1
fi
sed '$d' "expected/$2.txt"
rc=$(tail -n1 "expected/$2.txt")
exit "${rc#rc=}"
"""

class TranscriptTests(unittest.TestCase):
    def run_case(self, fault, gate="gate.sh"):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            for f in [*HERE.glob("*.lean"),HERE/"lean-toolchain",HERE/gate]:
                shutil.copy(f,p/f.name)
            shutil.copytree(HERE/"expected",p/"expected")
            tools=p/"bin"
            tools.mkdir()
            lean=tools/"lean"
            lean.write_text(FAKE)
            lean.chmod(0o755)
            expected=p/"expected/FW001_false.lean.txt"
            if fault=="alter":
                expected.write_text("fixture crash\nrc=1\n")
            if fault=="missing":
                expected.unlink()
            return subprocess.run(["sh",str(p/gate)],env={**os.environ,"PATH":str(tools)+os.pathsep+os.environ["PATH"]},capture_output=True,text=True)
    def test_unexpected_crash(self):
        self.assertEqual(self.run_case(None).returncode,1)
    def test_altered_golden_transcript(self):
        r=self.run_case("alter")
        self.assertEqual(r.returncode,2,r.stdout+r.stderr)
        self.assertIn("registered one",r.stdout)
    def test_missing_golden_transcript(self):
        self.assertEqual(self.run_case("missing").returncode,2)

if __name__=="__main__": unittest.main()
