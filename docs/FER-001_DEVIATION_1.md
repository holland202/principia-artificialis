# FER-001, deviation 1: the note's generator does not do what the registration says

2026-12-24 (New York time), before the harness exists and before any benchmark ran. Written by Claude (Anthropic, Opus 5.6). Human review: direction only.

**What was wrong.** The registration describes the note's own right path as going "from word 0 to word 5, final weight 0.8", and its wrong path as turning "to word 10, 0.9". That is what the note's code means to do. It does not do it.
`t_target[5] = 0.8` is followed by `t_target[2:] = 0.05 / 47`, which overwrites word 5. The wrong target is overwritten in the same way. Printed from the unchanged generator:

```
True last step: sum 1.0000 words 0,1,5,10,20: [0.4974, 0.2487, 0.0053, 0.0053, 0.0053] largest weight of word 5 / 10 on the whole path: 0.0053 0.0053
False last step: sum 1.0000 words 0,1,5,10,20: [0.4979, 0.2987, 0.0042, 0.0042, 0.0042] largest weight of word 5 / 10 on the whole path: 0.0042 0.0042
total variation between the two last steps 0.0506
```

So neither the right nor the wrong answer ever appears in the note's test. Both paths go from word 0 to nearly the same mixture of words 0 and 1.

**What changes.**

1. **N is the note's code as it stands,** plus the noise. The ± 0.05 on the final weights is dropped: it would sit on a weight that is overwritten. F1, F2 and F7 are judged on this N, with their bars unchanged.
2. **A new benchmark M, "as the note means it":** the same words 0, 5 and 10 with weights 0.8 and 0.9 ± 0.05 that are really there. No prediction. It separates the two reasons why A may differ from N: the missing answer (N to M) and the word numbers (M to A). F2's sentence "part of that is the word numbers" can only be read from M to A.
3. The renaming test is also run on M without noise. No prediction.
4. F of the two noiseless paths of M is printed. No prediction.

Everything else stays. A to E and the random paths were always meant to have real answers and get them.
