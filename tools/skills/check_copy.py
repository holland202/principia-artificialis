#!/usr/bin/env python3
"""Check that this repository's copies of the research skills match their source.

The 18 skills in .claude/skills/*/SKILL.md are generated in
holland202/sovereign-veritas by tools/skills/build.py. This repository has no
generator; it carries copies. SOURCE.json (beside this file) pins the source
commit and the SHA-256 of every copied SKILL.md.

    python3 tools/skills/check_copy.py             # check the copies
    python3 tools/skills/check_copy.py --selftest  # prove the check can fail

Exit codes: 0 every pinned file present and identical, and no unpinned skill;
1 a copy differs, is missing, or a skill exists that the manifest does not
list; 2 the check could not run (manifest missing, unreadable or empty).
Line endings are compared as LF (a Windows checkout may write CRLF).
Standard library only.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = HERE / "SOURCE.json"


def check(root: Path, manifest_path: Path) -> tuple[int, list[str]]:
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        files = manifest["files"]
        if not isinstance(files, dict) or not files:
            raise ValueError("manifest lists no files")
    except Exception as exc:  # any manifest problem means we could not look
        return 2, [f"cannot read manifest {manifest_path}: {exc}"]

    problems = []
    for rel, expected in sorted(files.items()):
        path = root / rel
        if not path.is_file():
            problems.append(f"missing: {rel}")
            continue
        # CRLF -> LF: a Windows checkout may convert line endings; Git stores LF.
        actual = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        if actual != expected:
            problems.append(f"differs from source: {rel}")
    for path in sorted((root / ".claude" / "skills").glob("*/SKILL.md")):
        rel = path.relative_to(root).as_posix()
        if rel not in files:
            problems.append(f"not in manifest: {rel}")
    return (1 if problems else 0), problems


def selftest() -> int:
    """Each case must give its expected exit code, or the check is not trusted."""
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        def fresh(name: str) -> Path:
            dst = Path(tmp) / name
            shutil.copytree(ROOT / ".claude" / "skills", dst / ".claude" / "skills")
            return dst

        files = json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]
        first = sorted(files)[0]

        intact = fresh("intact")
        results.append(("intact copies pass", check(intact, MANIFEST)[0], 0))

        edited = fresh("edited")
        p = edited / first
        p.write_bytes(p.read_bytes() + b" ")
        results.append(("one byte added fails", check(edited, MANIFEST)[0], 1))

        removed = fresh("removed")
        (removed / first).unlink()
        results.append(("one file removed fails", check(removed, MANIFEST)[0], 1))

        extra = fresh("extra")
        (extra / ".claude/skills/unlisted").mkdir()
        (extra / ".claude/skills/unlisted/SKILL.md").write_text("x\n", encoding="utf-8")
        results.append(("unpinned skill fails", check(extra, MANIFEST)[0], 1))

        empty = Path(tmp) / "empty.json"
        empty.write_text('{"files": {}}', encoding="utf-8")
        results.append(("empty manifest cannot pass", check(intact, empty)[0], 2))

    passed = 0
    for name, got, want in results:
        ok = got == want
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {name} (exit {got}, expected {want})")
    print(f"{passed}/{len(results)} self-tests passed")
    return 0 if passed == len(results) else 1


def main() -> int:
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    if sys.argv[1:]:
        print(__doc__)
        return 2
    code, problems = check(ROOT, MANIFEST)
    for line in problems:
        print(line)
    if code == 0:
        n = len(json.loads(MANIFEST.read_text(encoding="utf-8"))["files"])
        print(f"{n} skill files match the pinned source")
    return code


if __name__ == "__main__":
    sys.exit(main())
