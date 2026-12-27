# FER-002: deviation 1 (2026-12-25, before any AUC or F value was looked at)

1. **The first measuring program ran out of memory** and was killed by the system (one answer needs a table of up to 400 × 151,936 numbers, and it held several copies). It had written 1 training line and 8 test lines. They were deleted unread. The program now works through 64 steps at a time. The formula is the same, and gate G1 was run again on the new version:

```
G1 largest difference to note.free_energy over 22 paths: 2.3e-13
```

2. **The noise check ran on the first 10 training answers,** not on test answers. The registration did not say which.

```
C-NOISE ten answers, three times: largest relative difference of F 0.0e+00
```

Claude (Anthropic, Opus 5.6) wrote this; human review: direction only.
