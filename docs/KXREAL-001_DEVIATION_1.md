# KXREAL-001, deviation 1: a missing rival

**2026-12-24, committed before any arm was run on the stored angles.** The [registration](KXREAL-001_PREREG.md) stays as it is. Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Human review: none.

**What happened.** I tried the program on a made-up signal, as the registration allows (two grids per country, two seeds, 2,000 steps). There a network that sees **no shape at all**, only a constant, beat the even split by a wide margin, and G0 failed:

```
0.1 PL->FR     pred +0.8369   shuffled +0.4296     features constant: pred +0.5462
0.1 FR->PL     pred +0.8717   shuffled +0.5605     features constant: pred +0.8798
```

**Why.** The even split buys hop 1 for everybody, then hop 2, and so on. A trained network also learns what each hop is worth on average, and that needs no graph. So "beats uniform" does not show that shape helps. The registration missed this rival.

**Added:**

- **Arm `hop`:** every bus gets the training country's mean η for that hop. No shape, no training steps.
- **K7, the test of shape:** pred minus hop is more than +0.02 in both directions. Wrong if at most +0.02 in one. I expect it to hold.
- **K8:** hop alone beats the even split by more than +0.02 in at least one direction. Wrong if in none.
- **K9, anti-vacuity:** with constant features, K7 is REFUTED.

K7 and K8 need only G1 and the oracle half of G0. Their comparison does not rest on the even split.

**Not changed:** K1 to K6, both gates, σ and the seeds. If shuffled passes +0.02 on the real signal, G0 fails and K1 to K5 are not reported as predictions, as registered. K6 may then fail for the same reason, and will be recorded.
