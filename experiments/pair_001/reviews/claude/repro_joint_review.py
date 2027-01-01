"""DEV_ONLY, made-up text, no model call. argv[1] = pair_001 folder at d55de51. Each line: what was done, what the code said."""
import contextlib, hashlib, io, json, os, subprocess, sys, tempfile
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode = True; sys.path[:0] = [sys.argv[1], sys.argv[1] + "/tests"]
import harness as h, autorun, rubric, run_claude, test_pair001 as T
say = lambda *a: print(*a)
def q(f):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try: return f()
        except (h.Refused, autorun.Halt, SystemExit) as e: return f"{type(e).__name__}: {str(e)[:110]}"
say("control, a changed answer        ", (lambda c: ((c.d / "raw/001.bin").write_bytes(b"x"), c.verify())[1])(T.started(["first words here"])))
c = T.started(["first words here"]); (c.d / "interrupted").mkdir(); (c.d / "interrupted/anything.txt").write_bytes(b"planted"); say("R1 planted interrupted/ file      recover:", q(c.recover), "| verify:", c.verify())
c = T.started(["first words here"]); c.next(); T.cut_at(2, None, lambda: c.add(b"KEEP THESE BYTES", 0)); (c.d / "interrupted").mkdir(); (c.d / "interrupted/002-raw-002.bin").write_bytes(b"OLD BYTES"); q(c.recover); say("R2 name already taken             old bytes still there:", any(b"OLD BYTES" == f.read_bytes() for f in (c.d / "interrupted").iterdir()), "| files:", sorted(f.name for f in (c.d / "interrupted").iterdir()))
c = T.started(["first words here"]); T.cut_at(1, .05, lambda: c.stop("the reader asked for it")); tail = c.halves()[1]; q(c.recover); say("R3 stop cut to", tail, " next prompt is given out:", isinstance(q(c.next), bytes))
c = T.started(["first words here"]); o = Path(tempfile.mkdtemp()) / "elsewhere"; o.write_bytes(b"first words here"); (c.d / "raw/001.bin").unlink(); (c.d / "raw/001.bin").symlink_to(o); say("R4 answer replaced by a symlink   verify:", c.verify())
c = T.started(["some quiet words"] * 30); (c.d / "raw/030.bin").write_bytes(b"changed"); say("R5 message 30 changed             export of 1 to 20:", str(q(c.export))[:120])
d = Path(tempfile.mkdtemp()); s = T.sheet(window=30); say("R6 sheet says window 30           check against 1 to 20:", rubric.check(s, {"claude_1": T.build.make("real_game")}))
d, t, o = T.two_sides(); T.theirs(t, "first message here"); a = T.step(o, b"call 405-555-0142 now"); b = T.step(o); hub = T.sh(d / "hub.git", "log", "--format=%s", autorun.BRANCH).splitlines()[0]; pub = subprocess.run(["git", "show", autorun.BRANCH + ":runs/mixed_1/raw/002.bin"], cwd=d / "hub.git", capture_output=True, text=True).stdout
say("R7 first call:", a); say("R7 second call:", b); say("R7 public now:", repr(pub), "| last commit:", hub)
d, t, o = T.two_sides(); T.theirs(t, "first message here"); T.step(o); before = T.sh(d / "hub.git", "rev-parse", autorun.BRANCH); T.sh(t, "push", "-q", "--force", "origin", "HEAD~1:refs/heads/" + autorun.BRANCH); r = T.step(o); say("R8 remote moved back              answer:", r, "| put back without a word:", T.sh(d / "hub.git", "rev-parse", autorun.BRANCH) == before)
