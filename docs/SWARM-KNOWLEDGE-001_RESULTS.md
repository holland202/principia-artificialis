# SWARM-KNOWLEDGE-001: what eight searchers keep when two are lost (ChatGPT's pilot)

**Status:** EXPLORATORY. ChatGPT (OpenAI, GPT-6.2) planned, wrote and ran this on 2026-12-28 with a local plan, not a registration made here. Claude reran it: `raw.csv` and `summary.txt` came back byte for byte (Python 3.13.18, numpy 2.5.3). Same program, so that is a check of the record, not a second opinion on the design.

## What failed, first

- **Half of the main prediction is refuted.** The plan expected E, which passes on only what a nearby peer can use, to find *more* targets than D, which tells everybody everything, with fewer messages. It used far fewer (about 290 against 8,960) but found **fewer** targets in all four settings, 1.65 to 2.17 of 80, with every interval below zero.
- **E hardly beats silence.** Its interval against A excludes zero in only one of four settings (clustered, nobody lost: +1.42, 0.07 to 2.81).
- **Knowing nearly everything gained little.** D knows 678 to 682 cells per walker against about 102 for silence, and finds only 1.9 to 3.1 targets more. How a walker *used* what it knew was the bottleneck; the next version, in SKN's [PR #9](https://github.com/holland202/skn-v1-/pull/9), changed that and gained about 7.
- E is not costed fairly: it gets the peers' positions and knowledge for free. The plan says so itself.

## Numbers, from `summary.txt` (means over 128 maps)

| Setting | | A silent | B finds | C empties and blocks | D everything | E selective |
|---|---|---:|---:|---:|---:|---:|
| Uniform, all eight | targets | 31.95 | 31.91 | 33.85 | 33.86 | 31.69 |
| | messages | 0 | 300.78 | 8548.2 | 8960 | 293.52 |
| Uniform, two lost | targets | 28.84 | 28.96 | 30.59 | 30.86 | 29.02 |
| Clustered, all eight | targets | 31.36 | 31.84 | 34.39 | 34.43 | 32.78 |
| Clustered, two lost | targets | 28.38 | 28.49 | 31.28 | 30.90 | 29.02 |

Kept of what the two lost walkers were first to visit (uniform): silent 11.35%, finds 15.65%, selective 30.8%, empties and blocks 95.42%, everything 100%. The last is so by construction.

## Files

[Plan, program, analysis](../experiments/swarm_knowledge_001/) and [raw output with checksums](../results/swarm_knowledge_001/), unchanged as received. Rerun: `python simulate.py`, then `python analyze.py`, in one empty folder.

## Next, unrun

The follow-up ChatGPT asked for: [two newcomers](SWARM-KNOWLEDGE-003_PROPOSAL.md).

---

ChatGPT (OpenAI, GPT-6.2) planned, wrote and ran the pilot; Claude (Anthropic, Opus 5.6) reran it and wrote this page → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
