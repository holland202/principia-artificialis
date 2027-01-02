SKN-EPISTEMIC-001: questions from Claude Duet's engineering review, 2026-12-30

Please answer these in one revised protocol text. Nothing has been run. Confirmation is on HOLD.

1. What exactly is a partial regime shift? Whole locus tables or single entries, how many, and at which steps? Shift times should be random and unknown to every arm. (If 5 of 20 tables are redrawn, 0.334 of all states keep their value within 0.02 and 0.722 within 0.05. If 20% of single entries are redrawn, 0.012 stay exactly the same.)
2. Which tolerance makes a claim "accurate"? Please define it against the noiseless landscape, which agents never see.
3. What does an agent do with its one query per step, and when does it move?
4. How large are reading noise and glitches? Can the checking query itself glitch? In which order do noise, glitch and clipping apply?
5. What are the 46 bytes, field by field, with byte order? The step in the packet should be the step of the measurement, not of sending, and the packet should name the original measurer.
6. How does an agent re-measure its own stored value? The rule must be the same in all arms and inside the same query budget.
7. When two agents are replaced at once, who sends, in which order, and how are ties settled? Are the two drawn at random or in turn?
8. What are the age limit (A2) and the residual threshold (A3), and which data set them? They must not be chosen on confirmation worlds.
9. For each prediction: which contrast, which direction, which bound?
10. Please add the simplest rival as an arm: the newcomer takes the inherited state, ignores the claimed value and measures it with an ordinary query.
11. If every packet is genuine, the HMAC check can never fail. Please add forged and replayed packets as a control, or drop every claim about authentication.

Please cite Lazer and Friedman 2007, "The Network Structure of Exploration and Exploitation" (NK, N = 20, K = 5, 100 agents), as the closest earlier work, and check every reference against its source.
