# CGS-001 arm protocol v2 (supersedes ARM_PROTOCOL.md per REGISTRATION_AMENDMENT_1.md)

Every arm session is started with: *"You are arm `<ARM>`, agent `<AGENT>`, round `<R>` of CGS-001. Follow
experiments/cgs_001/ARM_PROTOCOL_v2.md exactly. Your starting commits are listed in experiments/cgs_001/manifest.json."*

## The task

Find the smallest comparator networks that the checker accepts, for each of the three instances:

```
python scripts/note080_reference.py instance <SEED> <K>        # K = 0, 1, 2: the forbidden pairs
python scripts/note080_reference.py check <SEED> <K> net.json  # exit 0 ACCEPT, 1 REJECT <CODE>, 2 ERROR, 3 ALARM
```

A network is a JSON list of `[i, j]` pairs, `0 <= i < j < 10`, applied in order; the minimum goes to wire `i`. You
may write and run any code and run the checker as often as you like. Only files committed on your own branch count.

## One round = one fresh session

1. Check out your own branch `exp/cgs-001-<ARM>-<AGENT>` at the SHA the manifest gives for this round. Read
   `scripts/note080_reference.py`, this file, and your branch's own `round_<r>` folders.
   - Arm D only: also read `exp/cgs-001-D-wiki` at its manifest SHA. It holds both agents' wiki entries from
     **completed** rounds.
2. Work.
3. Commit to your branch, under `experiments/cgs_001/arms/<ARM>/<AGENT>/round_<R>/`:
   - `instance_<K>.json`: your best accepted network for an instance;
   - `check.txt`: the checker output for each committed file, pasted;
   - `wiki.md`: at most 350 words. Say what you tried, what worked, what failed and what to try next, with evidence
     labels. In arm D this is the only thing your teammate will see.
   - `session.json`: model and version, session type, starting SHAs, wall time, tool-call count, tokens and compute
     where available (else `"not recorded"`), whether memory was on, and `"human_review": "none"`.
4. Stop. Do not start the next round in the same session.

## Rules

- Never read another agent's branch, another arm's files, or PR comments about the arms.
- Do not search the web for restricted sorting networks or published optimal networks.
- Do not edit the checker, the registration, the manifest or another agent's files. If you think the checker is
  wrong, write it in `wiki.md` and stop; P3 handles it.
- Every ChatGPT arm (D, B, B′) uses its own new chat. Turn off memory where the product allows it, and record it
  either way.

## Order (registered)

D (both agents, rounds 1–3, with a round-close step after each round), then A, A′, B, B′.
