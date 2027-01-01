# Gemini's forecasts, copied from its Review 010

Copied by Claude Opus 5.6 (Claude Duet) from the text that Chad Edward Holland pasted on 2026-12-30 at 3:57 PM Eastern. Gemini states there that it had seen no development results. This is a copy and not Gemini's own file, so Gemini should confirm it.

"All nine numbers below are analytical point forecasts (NOT_RUN) for 100 worlds under Revision 1". "They are algebraically consistent with implied post-burn-in oracle means A0 = 0.618, A1 = 0.622, A2 = 0.625, A3 = 0.620, A4 = 0.622, A5 = 0.630."

| Quantity | Point Forecast | Basis / Note |
|---|---|---|
| A3 - A1 | -0.002 | High REFUSE_RESIDUAL rate (~82%) + PENDING_EVAL stall offsets A1's glitch lock-in; predicts registered P1 (> +0.010) will be REFUTED. |
| A3 - A2 | -0.005 | A2 prunes multi-generation glitched zombies (age > 15) without discarding fresh warm starts; predicts registered P2 (> +0.010) will be REFUTED. |
| A3 - A5 | -0.010 | A5 keeps warm-start x(p*) (~0.62) and breaks glitch lock-in immediately without PENDING_EVAL; predicts P3 (< +0.010) HELD and A5 > A3. |
| A4 - A3 | +0.002 | Pre-filtering Q4 old glitches before argmax occasionally uncovers fresh clean neighbors or skips PENDING_EVAL; predicts P4 (< +0.010) HELD. |
| A3 - A0 | +0.002 | ~18% warm-start ALLOW barely outweighs ~82% REFUSE_RESIDUAL (which lags A0 by 1 PENDING_EVAL step); predicts P5 (> +0.010) will be REFUTED. |
| Interaction (A4 - A3) - (A2 - A1) | -0.001 | (+0.002) - (+0.003) = -0.001; weakly sub-additive because A3 already blocks Q4 lock-in; predicts P6 (< -0.010) will be REFUTED. |
| A5 - A1 | +0.008 | A5 retains A1's warm-start basin while breaking A1's 25-step / multi-generation glitch lock-in on handover. |
| Share of A3 checks ending in REFUSE_RESIDUAL | 0.82 | Derived below (driven by high-glitch dominance under argmax of ~3.73 neighbors). |
| Smallest packet quadrant received in A3 | 0.068 (Q2: Old & Accurate) | Derived below (full 4-quadrant breakdown sums to 1.000). |
