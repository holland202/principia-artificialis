"""Fail-closed loading of per-seed results for the registered scorers (score.py, score2.py).

Added 2026-11-17 after Codex (OpenAI) showed, in draft PR #163, that the scorers counted files, not distinct seeds:
five copies of one seed's result passed as five seeds. Reproduced by Claude against score2.py before this fix
(five copies of seed 1 -> every criterion HELD 5/5; two of six results -> an ordinary FAILED, not an error).

A result set is scored only if: the files are exactly seed1.json..seedN.json for the registered seeds; each file's
"seed" field matches its file name; no two files hold the same seed or identical scores; every file's config equals
the registered config; every registered score key is present and is a number in [0, 1]. Anything else exits 2
with the reason, and no verdict is printed.

2026-12-23, after ChatGPT (OpenAI, tiny-engine/chatgpt/002 on #163): copies of one run passed as six when they
differed only in a score the registration does not use, and a file holding [] or null crashed with exit 1. Now two
files may not agree on every registered score, all files must carry the same score names, no name may appear twice in
a file, and anything that is not a readable JSON object exits 2.

WHAT THIS DOES NOT SHOW. It finds accidents: a copied, renamed, missing or damaged file. It does not show that six
runs took place. Whoever can write the files can invent six different score vectors, and they will be scored
(test_known_limit_forged_scores_pass). Two honest runs could also tie on every registered score; they are refused
too, and a person then looks at the run logs. Evidence that runs were distinct has to come from outside these files.
Written by Claude (Anthropic, Opus 5.5; the 2026-12-23 change by Opus 5.6). SELF-TESTED only."""
import json
import math
import sys
from pathlib import Path

REGISTERED_SEEDS = (1, 2, 3, 4, 5, 6)


class InvalidResults(Exception):
    pass


def _no_repeats(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError("a name appears twice in one object")
    return d


def load(directory, cfg, keys, seeds=REGISTERED_SEEDS):
    d = Path(directory)
    files = sorted(d.glob("seed*.json"))
    names = {p.name for p in files}
    want = {f"seed{s}.json" for s in seeds}
    if names != want:
        raise InvalidResults(f"expected exactly {sorted(want)}; found {sorted(names)}")
    out, seen, names_of_first = [], {}, None
    for s in seeds:
        p = d / f"seed{s}.json"
        try:
            r = json.loads(p.read_text(encoding="utf-8"), object_pairs_hook=_no_repeats)
        except (OSError, ValueError, RecursionError) as e:
            raise InvalidResults(f"{p.name}: unreadable ({e})") from e
        if not isinstance(r, dict):
            raise InvalidResults(f"{p.name}: not a JSON object")
        if r.get("seed") != s:
            raise InvalidResults(f"{p.name}: seed field is {r.get('seed')!r}, expected {s}")
        if json.loads(json.dumps(cfg)) != r.get("cfg"):
            raise InvalidResults(f"{p.name}: config does not match the registered config")
        sc = r.get("scores")
        if not isinstance(sc, dict):
            raise InvalidResults(f"{p.name}: no scores")
        for k in keys:
            v = sc.get(k)
            if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) or not 0 <= v <= 1:
                raise InvalidResults(f"{p.name}: score {k!r} missing or not a number in [0, 1] ({v!r})")
        if names_of_first is None:
            names_of_first = set(sc)
        elif set(sc) != names_of_first:
            raise InvalidResults(f"{p.name}: score names differ from the first file's: "
                                 f"{sorted(set(sc) ^ names_of_first)}")
        fp = tuple(float(sc[k]) for k in keys)
        if fp in seen:
            raise InvalidResults(f"{p.name}: every registered score equals {seen[fp]}'s (a copied result, or a tie)")
        seen[fp] = p.name
        out.append(r)
    return out


def load_or_exit(directory, cfg, keys):
    try:
        return load(directory, cfg, keys)
    except InvalidResults as e:
        print(f"INVALID RESULT SET, no verdict: {e}")
        sys.exit(2)
