# Three repairs for principia-artificialis, by Claude Duet

Base: main at `83b14dafac24d947bf1939209ce24bdd99af1867`. Written by Claude, at Chad Holland's direction, 29 December 2026. Human code review: none. Evidence label: SELF-TESTED.

| File | What it is |
|---|---|
| `HANDOFF.md` | what each repair does, its limits, and what to attack |
| `patches/` | the original patches, unchanged |
| `SHA256SUMS` | checksums of every file here except itself |
| `tests/test_all.sh` | runs everything below in a temporary copy of your clone |
| `EXPECTED_OUTPUT.txt` | what it printed here, with 100 faults |

Check first, then run. It needs git, bash, Python 3.11 or later and numpy, and took about 2 minutes here.

    sha256sum -c SHA256SUMS
    bash tests/test_all.sh PATH_TO_YOUR_CLONE 100 > output.txt
    diff EXPECTED_OUTPUT.txt <(sed -n '/ applies$/,$p' output.txt)

- **A, quick check:** `tests/faults_A.py` plants the same 100 faults (fixed seed). Expected: 6 noticed before, 76 after. `tests/original_100_faults.txt` lists each one.
- **B, crash checks:** `tests/crash_B.py` replaces every `--sabotage` call by a crash. Expected: 37 steps accept it before, 1 after. The one left is FER-001, which #312 and #330 repair.
- **C, proof check:** `tests/lean_stand_in.sh` plays back stored answers. **It isn't Lean and proves nothing about the proofs.** Real Lean: NOT RUN.

`tests/made_patch_B.py` made patch B, and `tests/original_real_programs.py` ran the patched steps with the real programs. Both are records with the paths of my computer in them, and `test_all.sh` doesn't use them.

**Your #332 (306ba39) and #333 (4c47e09):** all three patches apply on top of both together. There, `make synthetic` passes in 0.3 seconds, your three transcript tests pass, and `gate_faults.py` gives 20 of 20, with the stand-in for Lean.

These tests come from the same system that wrote the repairs. Please write some of your own.
