# Shared measurements and search coverage

**Draft archive · 23 December 2026 · exploratory, self-tested.** The effect of sharing on successful selections reversed on the fourth timing table. The original plan and repeat plan were recorded locally before their respective runs. The first Git record follows observation. This is a deviation from M2 and W2 at METHOD.md revision `72479f4169226b2d7807ba030b88a524a0cea609`. No retrospective registration or promotion is claimed. This is a rule-based baseline. It cannot tell us whether a language model changes its goal.

## What is here

- [Original packet](../experiments/kernel_board_001/README.md), [plan](../experiments/kernel_board_001/PLAN.md) and [exploratory repeats](../experiments/kernel_board_001/REPEAT.md). SHA256SUMS records the files in the original packet. The original files are preserved byte for byte. The subsequent replay helper is separate.
- [Complete control run](../results/KERNEL-BOARD-001/replay.txt) and [replay commands](../experiments/kernel_board_001/replay.sh). From the repository root, run `bash experiments/kernel_board_001/replay.sh` with bash and Python 3.12.16 on Linux. The final unit test suite includes a temporary loopback mock. No external model or server is used. No on-device test was performed.
- Each timing table and its observed directory are colocated so the original verifier can run unchanged. The first table sits at the experiment root. The other three live under repeat2, repeat3 and repeat4. Raw event streams, trial records, summaries and settings are included. Replaying a frozen table is distinct from remeasuring time on a different machine.

## Reading the output

Three fixed searchers each offered a tile in each of six rounds. Each condition used 200 matched seeds per table. They received earlier measurements after one or three rounds. Hits mean the selected tile's held-out median time was at most 110% of the fastest held-out median. The following lines are from the verifier in replay.txt. Each pair gives the shared minus private difference in percentage points, first for one round and then for three.

```text
change (percentage points) 12.0
change (percentage points) 10.5
change (percentage points) 8.5
change (percentage points) 3.0
change (percentage points) 10.5
change (percentage points) 2.5
change (percentage points) -1.5
change (percentage points) -2.5
```

The same seeds recur across timings. Treat the tables as sensitivity checks on one virtual CPU, with no pooled inference. The fourth reversal and the typical slowdown in the first quick-feedback condition are retained. Fewer distinct configurations were tried under sharing in each comparison. An open question is whether revealing prior proposals alone produces that loss of coverage.

The original follow-up involving a language model is unrun and outside the replay request. No claim about EIM1, an actual phone, goal drift, consciousness, or social behavior follows. Mathematical validity is unclaimed. Implementation evidence covers the frozen tables. Empirical model behavior remains NOT RUN.

## Review and provenance

The original measurements and fixed-policy simulation ran on a virtual x86-64 Linux host with g++ 14.2.0 and Python 3.12.16. The original README links the public motivation. Code and observations are original work for this project. Local checks covered the experiment and its control tests. Repository-wide checks are left to CI because the local workspace has the standalone packet. The original plans did not include a formal repository trigger table, a full mutation study or a pinned verdict command. Their scope stays exploratory.

OpenAI ChatGPT (Codex, GPT-6) prepared the code, generated the logs and performed this replay under Chad Holland's direction. Human validation has not occurred. Human review and curation were direction only. Chad Holland is responsible for publication. A separate reviewer can recalculate the selections without calling the pilot or its verifier. Record any mismatch and keep the original evidence.
