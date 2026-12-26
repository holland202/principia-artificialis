# SWARM-003 · Does a real, tiny transformer earn its place as swarm memory?

**2026-12-26 · exploratory design freeze, before model execution.** Not a PA-approved study, a benchmark of real devices, an accuracy claim or a deployment. METHOD.md at 1deb99da6addd4e94270421825397077dcc824b5. [SWARM-002](SWARM-002_RESULTS.md) already seen: simple combined marks beat the two-find rule. New task: at the same move budget, can a learned key–value lookup recover useful find locations from delayed local inboxes, and does it beat a direct table?

## Known inputs and roles

Use the public [Tiny Engine 165K, version 2 seed 1](https://huggingface.co/holland202/tiny-engine-165k/tree/3891ab2ef59c3b6a82e7cd2e5548563a577d1333), as in the repository's earlier Tiny Engine work. Actual frozen FP32 parameters, not a generated stand-in; no downloading in the runner, remote code, pickle, fine-tuning or model services. Only accept engine2_seed1.safetensors (SHA-256 246854c791ec42af0a58f9fbaf1551ed1bebfc45e360f0b5afaa9837c9797064, md5 f4909d7b5e215cb32e19871db9039419). Implement the two-layer, two-head, width-128 pre-LN causal transformer, RoPE on layer 0 only, from the inspected [source](../experiments/tiny_engine/engine.py) (CFG2) in NumPy. Decode by argmax over all 130 logits. No correction by table. A token outside 64–127 gives no guidance. This is in-context retrieval from real simulated experience, not an autonomous planner. Movement is scripted.

[Source excerpts and hashes](external/swarm_003/sources.json) checked against the publisher pages and model manifest. Use only published clock options and the microcontroller SRAM figure as anchors. The rest are stress-test assumptions. No throughput, battery, deployment, accelerator or device equivalence inferred. Recheck live sources and append changes before a merge more than 72 hours after retrieval.

## Protocol and controls

- Use the SWARM-001 generator, start, collection, tie draws, personal and group avoidance and 160-step horizon. SWARM-002 seeds, pilot and sizing (600–619) excluded. **3000–3031 inclusive × uniform, clustered**. One synchronous packet per walker per peer per step 1–160 carries source, tick, cell and whether a new discovery occurred there. Simultaneous arrivals all observe the same event, one pickup. Start is common knowledge. No unseen targets, true layout or other inboxes as policy input.
- Messages appear before movement, own observations always next tick. Ideal peers next tick. For impaired links draw two uniforms per directed transmission in tick/sender/receiver order, skipping self, Random(30000+seed), same tape across policies. Drop if first <0.20; otherwise add 1+floor(4 × second) ticks beyond next tick. Count last-tick sends too; no end-of-episode flush. Keep newest source timestamp per cell for visits and per tile for finds (tie: larger cell ID). Age from source tick, not delivery. Marks valid at ages 1..20. No duplicate boost or time reversal.
- Divide the grid into 25 tiles, 8×8 each. Key 1+5×floor(x/8)+floor(y/8); value 64+8×(x mod 8)+(y mod 8). Every four moves (decisions 1,5,…,157), if the current tile has a recent find, query that tile from the sorted current key–value list: BOS=0, pairs, QRY=129, key. For up to four moves, rank the Avoid survivors by max(0,5−wrapped Manhattan distance) to the returned cell while the original mark has not expired. No lead → Avoid. Retain the queried tile for decoding even if the walker leaves it. Every policy gets the same one tie draw per walker per move.
- Five policies: **avoid** (no lookup), **table** (direct lookup, no modeled inference cost), **matched** (table with the same eligibility as the model), **tiny** (model argmax when eligible), **shift** (matched table with both local coordinates advanced by 4 modulo 8). Shift is a wrong-place control, not learned. Table is the simplest practical rival. All retain the same inbox and visit rule. Interventions affect future inputs; separately count token mismatches on Tiny's own requests.
- Four conditions: **ideal**, **links** only, **limits** only, **both**. Without limits every node can infer. With limits, nodes 0–2 use a 4.32 GHz phone-like envelope, 3–5 a 1 GHz small-board envelope, 6–7 a 150 MHz microcontroller envelope. Require 660,480 bytes of resident FP32 weights; allow 2 MiB each on the first six and 520,000 bytes on the last two. No quantization, flash streaming or offloading. Then require ≤1 ms at an assumed one MAC/cycle, counting 2 × (4L × 128² + 2 × 128 × L²) + 128 × 130 for L tokens. Ignore activation memory, overhead and parallelism. This is arithmetic budgeting, not emulation or latency measurement. RAM veto precedes deadline; any veto falls back to Avoid for that block. Do not charge this artificial budget to the direct table.
- [Sizing](../results/swarm_003/sizing.txt): 64 maps × 5 × 4 = 1,280 runs, 5,120 target opportunities per condition/policy. No model outcomes seen. Pooled integer counts only; show each layout and condition, including all misses. Freeze ordering as listed (condition, layout, ascending seed, policy). SHA-256 of LF CSV of integer observations including header; record query inputs and predictions separately. No interim selection.

## Predictions made before model execution

1. **P1** In ideal conditions Tiny differs from the direct answer on at most 10 executed lookups across the panel. Require ≥100 calls or UNVERIFIED. This is a count on these open prompts, not a population accuracy estimate.
2. **P2** With both impairments, Tiny collects at least 26 more targets than Avoid on clustered maps (≥1 percentage point over 2,560).
3. **P3** With both impairments, Tiny collects at least 26 more targets than Shift on clustered maps.
4. **P4** With both impairments, Tiny finishes within ±51 targets of the uncapped Table over both layouts (within 1 point over 5,120). Parity need not justify a transformer.

HELD iff the respective inclusive bound is met, otherwise REFUTED. Also report the direct Table minus Tiny, Tiny vs Matched, and the separate network and resource contrasts. No tuning if a prediction misses.

**Pre-mortem.** A dead readout could pass on few calls: require uses, changed decisions and a nonempty lookup log. A stale packet could resurrect a find: test age 20/21 and out-of-order delivery. A simulator could hand the answer to the neural arm: the model sees tokens only, check a known lookup with two swapped values; sabotage replaces every model output with an invalid token and must be rejected (exit 1). Test shape/checksum, memory/deadline boundaries, tile round-trip and ideal Avoid equality to the pilot. Missing, malformed or duplicate rows, invalid controls, or no veto of either type under limits → UNVERIFIED. Pin outcomes and digest separately. Check all three first sample seeds (3000–3002, both layouts); human review pending.

## Trigger table

| Control | Answer |
|---|---|
| C-FEAS | Yes. [Sizing script](../experiments/swarm_003/size_panel.py), opportunity ceilings, memory, compute and baseline headroom. No pre-look at test outcomes. |
| C-NOISE | No stochastic inference or timing in verdicts. Fixed draws and single-threaded kernels. Floating-point portability untested. |
| C-STAT | No inference beyond exact finite totals on this enumeration. |
| C-EVID | No evidence adjudication; source time and stale/out-of-order inputs are simulator tests. |
| C-INDEP | No independent claim. Self-test only. |
| C-EXT | Yes. Public frozen weights and excerpt record above; no outside execution. |
| C-DEVICE | Yes for transfer identity. Public file digests above. No actual device claim; S25/other physical runs NOT RUN. |
| C-BUILD | Yes. Eager checks, sabotage and pin. Promotion mutation suite not done. |
| C-EXPLORE | Yes. SWARM-001-X1/X2 and SWARM-002 known; disjoint seeds. |
| C-METHCOMP | No methodology comparison. |
| C-PRIVATE | No personal or restricted data. |
| C-DESIGN | Simulation, conformance on enumerated inputs only. No causal field or population claim. |
| C-HOLDOUT | Yes. Public, disjoint seeds; no blind accuracy claim or training. |
| C-SYNTH | Yes. Two synthetic generator classes, four budgets; report distinct sets and outcomes. Named sample awaits human inspection. |

**Next unrun check:** test memory retention at equal communication and storage cost, only after a new freeze. Not permission to create a new repository. ChatGPT (OpenAI, GPT-6.2-based; exact build ID unavailable) designed the test after inspecting pilot results, SWARM-002, the public release, earlier model code and sizing only. Human review: direction only; no editing or validation claimed. Owner retains decisions.
