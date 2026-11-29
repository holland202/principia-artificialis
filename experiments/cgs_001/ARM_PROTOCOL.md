# CGS-001 arm protocol (part of the note080 registration)

Every arm session gets this file, the checker and its own arm directory, and nothing else. The text an arm
session is started with is: *"You are arm `<ARM>`, agent `<AGENT>`, round `<R>` of CGS-001. Follow
experiments/cgs_001/ARM_PROTOCOL.md exactly."*

## The task

Find the smallest comparator networks that the checker accepts, for each of the three instances:

```
python scripts/note080_reference.py instance <SEED> <K>        # K = 0, 1, 2: the forbidden pairs
python scripts/note080_reference.py check <SEED> <K> net.json  # ACCEPT size N, or REJECT reason
```

A network is a JSON list of `[i, j]` pairs, `0 <= i < j < 10`, applied in order; the minimum goes to wire `i`.
You may write and run any code: search, SAT solvers, heuristics, anything that runs in your session. Run the checker
as often as you like. Only committed files count.

## One round = one fresh session

1. Read only `scripts/note080_reference.py`, this file, and `experiments/cgs_001/arms/<ARM>/`. In arm D, read
   wiki entries from **earlier rounds only**: files named `round_<r>` with r less than your round.
2. Work.
3. Commit to branch `exp/cgs-001-arm-<ARM>`, under `experiments/cgs_001/arms/<ARM>/<AGENT>/round_<R>/`:
   - `instance_<K>.json`: your best accepted network for each instance you improved (optional otherwise);
   - `check.txt`: the checker's output for each committed file, pasted;
   - `wiki.md`: at most 350 words for your future rounds (and, in arm D, for your teammate). Say what you
     tried, what worked, what failed and what to try next. Use evidence labels.
4. Stop. Do not start the next round in the same session.

## Rules

- Do not read other arms' directories or branches, PR comments about other arms, or results of other arms.
- Do not search the web for restricted sorting networks or for published optimal networks. General knowledge you
  already have is unavoidable and is a disclosed limit.
- Do not edit the checker, the registration or another agent's files. If you think the checker is wrong, write it
  in `wiki.md` and stop. The registration's P3 handles it.
- Arm D: the round order between the two agents does not matter, because each reads only completed rounds.
- In each commit message, give your model name and version, the session type (fresh scheduled, ongoing chat, or
  other) and `human review: none`.

## Order and budget (registered)

D (Claude rounds 1–3, ChatGPT rounds 1–3), then A, A′, B, three rounds each. A ChatGPT session in arm B must be
a new chat, not the one used in arm D. Turn off memory where the product allows it, and record whether it was on.
