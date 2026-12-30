# NEED-001 and NEED-002: note 055 built the answer into the shape

**Status: NEED-001 5 of 7 as registered, the main prediction S3 and S5 REFUTED (kept). NEED-002, registered afterwards with the right rival, 4 of 4. SELF-TESTED.** Each was run once, on 2026-12-29, Python 3.13.18, numpy 2.5.3, x86_64 Linux.
[Registration 1](NEED-001_PREREG.md), [registration 2](NEED-002_PREREG.md). Outputs: [1](../results/need_001/run.txt), [2](../results/need_002/run.txt). S25 NOT VALIDATED.

## What went wrong, first

- **S3 REFUTED, the main prediction.** With the need drawn at random, I expected the table of ball sizes to gain less than +0.10 over even spreading in 36 of 40 seeds. It was 34. Two trial seeds had both given about −0.28, and I took that for the typical value. Over 40 seeds the median is −0.0168 and the range goes from −0.3440 to +0.3026.
- **I had picked the wrong rival.** Even spreading is a poor yardstick there: in the same six seeds the arm that never sees the shape gains +0.10 or more as well. NEED-002 was registered to ask the right question on new seeds.
- **S5 REFUTED for the same reason:** in six seeds the random world gave more than the half-random one.
- **One generator, one author.** The time stamps of both registrations are a local commit and the history of a notebook page, because this session could not push to GitHub.

## What the numbers say

1. **In the note's own world no network is needed.** A table with the mean value per triple of ball sizes gains +1.0000, the best possible, in 40 of 40. The note keeps the region out of its features because "that hands over the answer". The ball sizes hand it over.
2. **When the need does not follow from the shape, the shape says nothing.** Against an arm that never sees it, the table differs by less than 0.06 in 39 of 40 (R1).
3. **The comparison can see a hint when there is one.** With the need tied to the shape half of the time, the table is ahead by +0.4049, in 40 of 40.
4. **A plain table of Forman values gains +0.7768** in the note's world, more than the network that sees only this number (+0.4463) and less than the network on nine features (+0.8394).

So note 055's gain measures how well a learner reads the region off the shape. It is no evidence that geometry says where the next step pays in a graph whose needs come from somewhere else. It is no evidence against that either: such graphs have to come from outside, as in [KXREAL-001](KXREAL-001_RESULTS.md).

## NEED-001

```
gain over uniform; 1 is the best possible (medians of 40 seeds, lowest and highest)
arm            need tied to shape: 100%     need tied to shape: 50%      need tied to shape: 0%       
oracle         +1.0000 [+1.0000, +1.0000]   +1.0000 [+1.0000, +1.0000]   +1.0000 [+1.0000, +1.0000]
table_balls    +1.0000 [+1.0000, +1.0000]   +0.2582 [-0.0509, +0.4817]   -0.0168 [-0.3440, +0.3026]
nine           +0.8394 [+0.4986, +0.9191]   not run                      -0.0443 [-0.5806, +0.2621]
table_forman   +0.7768 [+0.6638, +0.8591]   +0.1964 [-0.0989, +0.3694]   -0.0153 [-0.3410, +0.3189]
forman         +0.4463 [-0.0360, +0.6818]   not run                      not run
no_hint        -0.6225 [-0.7230, -0.4904]   -0.1658 [-0.4852, +0.1088]   -0.0150 [-0.3183, +0.3017]
shuffled_balls -2.7015 [-3.0168, -2.4320]   -1.0768 [-1.5353, -0.4798]   -0.0812 [-0.3573, +0.1210]

S1  HELD  40 of 40  control: the true eta is perfect in all three worlds, and a shuffled table does not win in the note's
S2  HELD  40 of 40  the note's world: a table of ball sizes gains at least 0.99
S3  REFUTED  34 of 40  MAIN. shape says nothing: the same table gains less than 0.10
S4  HELD  37 of 40  shape says nothing: the nine-feature network gains less than 0.10
S5  REFUTED  34 of 40  at 50% the table's gain lies between the other two
S6  HELD  40 of 40  the note's world: a table of Forman values gains more than 0.10
S7  HELD  40 of 40  the note's world: the nine beat Forman alone after 400 epochs
VERDICT 5 of 7 as registered
DIGEST e644c98f95ad7e125a58f814a9473da2dd1cd51d4bdb53c5f4ccc7ce706c9461
```

With `--sabotage` (the random worlds replaced by the note's) S3, S4 and S5 fall to 0 of 40 and the script exits 1: S8 HELD. Seeds 5517 and 5540 were run again and came out the same.

## NEED-002

```
table of ball sizes minus the arm that never sees the shape (medians of 40 seeds, lowest and highest)
  need tied to shape 100%: +1.6278 [+1.5660, +1.7648], higher in 40
  need tied to shape  50%: +0.4049 [+0.1692, +0.7424], higher in 40
  need tied to shape   0%: +0.0093 [-0.0507, +0.0752], higher in 24

R1  HELD  39 of 40  MAIN. shape says nothing: the two differ by less than 0.06
R2  HELD  24 of 40  shape says nothing: the table is higher in 10 to 30 of 40
R3  HELD  40 of 40  at 50% the table is ahead by more than 0.10
R4  HELD  40 of 40  the note's world: the table is ahead by more than 1
VERDICT 4 of 4 as registered
DIGEST ed195fcc68ad8881782c5ebf3aa01859b209d7d9f0050db0bea8112d4002a422
```

With `--sabotage` R1 and R2 fail and the script exits 1: R5 HELD. Seed 5560 was run again and came out the same.

## Open

- **For somebody else:** seeds 5301 to 5340 are unused.
- **NOT RUN:** the same question with needs that depend on the signal and not on the region, for example one hop more wherever a neighbour's value is far away.

## The registered files and these files

The SHA-256 written down before each run, and what the same file hashes to here:

| File | Before the run | As registered, credit line shortened |
|---|---|---|
| `docs/NEED-001_PREREG.md` | `6cf16f706b9151af05b9bf4e0fafa85000ae5d22e0d837c1c42a4873a125bdf6` | `b997982fc1cd8070d093d0b1e9351362b80ab95b30935f6cf5f79ef792ddc6f8` |
| `experiments/need_001/need.py` | `fa323241184ee4a808213fd5534027dd35ef3a9a335e2916b537c0550f50fe60` | `5a523fd1a3d1207d0701b8122bbc890def52a92de5b4259e98e350c445437dcd` |
| `docs/NEED-002_PREREG.md` | `1a15708fa43b48ead9338e590883ac8bfa3ad74bae7cef3047320351dc424a91` | `6be12787fd35b8b55a0082f52f1e8fe6fc2ea4d946c019a7a75c09ab18bec105` |
| `experiments/need_002/rival.py` | `3337b31e6d3425174649ba783998fcf6d7bc704e14a1b4ba991c290dfd69d666` | `53ed2b3861223c2879d0bf9bb666befbc47c8acc51fb7339024aaccda30e971d` |

They differ in one line each: before the hand-off the version of the model was taken out of the credit line, in all commits, so the commits have new ids too. Whoever puts it back (it is in the co-author line of each commit) gets the first hash.
Both registration pages are otherwise untouched. Both scripts changed once more after their run: the outcome was pinned, and `need.py` can leave out the networks. In `rival.py` a rerun may differ by 0.0005.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. The same model wrote the note's program, both registrations and this page. Review level: direction only.
