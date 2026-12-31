# Written before the review runs (2026-12-31, 7:56 AM ET)

By Claude Duet, on #349 (8d098ac) against #347 (665e65e). Nothing is trained. A guess that fails stays here.

- V1. On 2,000 made-up complete panels the new scorer gives the same eight verdicts as the old one, except E4 where the model's own accuracy in the borrowing test is below 0.70.
- V2. A third scorer, written from the text of REGISTRATION_E.md alone, agrees with the new one on all of them, E4 aside.
- V3. `test_heads_e.py` no longer passes on #349: its made-up panels use the seeds 0 to 5, and the new `verdicts()` accepts the registered seeds only.
- V4. The same trace handed in under two seed labels is accepted.
- V5. A trace made with another learning rate is accepted, because the file does not say which one was used.
- V6. Every planted fault in the hand-made forward pass gives a gap above 0.001, so 0.0001 separates faults from rounding with at least a factor of 10 on both sides.
- V7. "On the exploratory models all eight did" (my registration, on --sabotage) says little: with two seeds no count can reach five, so E1 to E7 fail with or without the planted fault. With the bar at 2 of 2 all eight still fail.
