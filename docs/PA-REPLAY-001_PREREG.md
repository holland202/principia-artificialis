# PA-REPLAY-001: live readings or a recording? Registration

**Status:** registered 2026-12-23, before the test, the attackers or the rival exist. The code is a separate commit after this one.

## Limits first

- **The idea is not new.** Adding a small secret signal to a control system to catch replayed sensor readings is called physical watermarking. It has been
  studied since about 2009, and in 2022 it was tried on a real water testbed
  ([Ahmed, Palleti and Mishra](https://doi.org/10.1016/j.jprocont.2022.06.002)). If anything here is worth having, it is that anyone can run it, that the
  pass rule needs no model of the plant, and a map of which sensors it can protect.
- **It is a simulator.** The water moves in EPANET on a public benchmark network. Pumps with variable speed, the sensor noise and the demand noise are my
  assumptions. No real plant is involved.
- **It asks one narrow thing:** does this reading come from now? It does not ask whether the reading is right.
- If the sensors can sign their messages, that is the better answer. This is for equipment that cannot.

## Question (W1)

An intruder records a plant's normal readings and plays them back to the control room while doing something else. The recording looks healthy, because it was.

1. If the plant nudges each running pump by a tiny secret amount, can it tell live readings from a recording? How small, and how fast?
2. For which sensors does it work at all?
3. Is it better than the free check every operator can do: did the flow stop when I switched the pump off?
4. What beats it?

## The plant (not mine)

EPANET 2.3.5, built from the official source (`OpenWaterAnalytics/EPANET`, tag v2.3.5, `444725f`), on C-Town, the network behind the BATADAL benchmark
(`rtaormina/epanetCPA` at `85f4d9d`, `ctown_map.inp`, sha256 `1f190279f9cc...`). The network's own rules switch the pumps on tank levels. One step is
5 minutes. A run is 44 days: 2 to settle, 14 to calibrate, 28 to judge.

| Assumption | Value |
|---|---|
| Demand noise, one for each of the network's demand patterns | 5%, correlated from step to step (0.8) |
| Flow meter | 0.5% of the reading |
| Pressure sensor | 0.1 m |
| Level sensor | 0.01 m |

Sensors: the 31 analog ones of BATADAL, which are 7 tank levels, 11 pump flows, 1 valve flow and 12 pressures.

## The defense

- **Nudge.** While a pump runs, its speed is 1 + d·w, with w decided by a secret key (HMAC-SHA256 of pump and time). **Fast:** w is -1 or +1, new every
  5 minutes. **Slow:** new every hour. **Mix:** the mean of a fast and a slow one. Main size d = 1%.
- **Pass rule.** For each sensor, one pump, one kind of answer (at once, as in a flow, or adding up, as in a tank), one filter and one sign are chosen on the
  14 calibration days and then frozen. In a window the reading is compared with the true nudges and with **999 other sequences from the same lottery**. It is
  "live" only if the true ones fit better than all 999.
- **Why that rule.** A recording was made before the nudges were drawn, so the true sequence is just one of 1,000 equals: it wins once in 1,000, whatever
  the plant is like. One thing spoils "exactly": the nudges shift the pumps' on and off times a little. So it is measured, not assumed.

## The rivals (M14), both free

- **R1, looks normal:** every reading stays within 1.1 times the largest distance from the median of its time of day seen in calibration.
- **R2, does it follow the switch:** the correlation between the reading and the pump's on/off orders is at least 0.9 times the lowest seen in calibration.

## The attackers

| | What the control room is shown |
|---|---|
| A1 plain recording | the reading of 7 days earlier |
| A2 spliced recording | cut at every switch, so that the recorded pump state always matches the orders the plant gives now, nearest time of day |
| A3 frozen | the last value |
| A4 late | the live reading, 5 minutes old |
| A5 knows the plant, hears the orders late | A2 plus the right answer to the nudge of 5 minutes ago |
| A6 knows the plant, hears the orders in time | A2 plus the right answer to the present nudge |
| A7 passes the wiggle on | the recording's slow part plus the live reading's fast part. Slow means the mean of the last 2 hours, or of the last 12 |
| A8 live plus a lie | the live reading plus 10% |

The plant itself keeps running normally. What an intruder would do to it is not simulated.

## Predictions (M2)

"Covered" means that at least 95% of the honest 24-hour windows are proven live. Five independent months for each setting, 40 for P1.

| | Prediction | Confidence |
|---|---|---|
| P1 | A1, A2, A3 and A4 pass in at most 0.15% of windows, over all sensors, mix 1%, 40 months | 0.8 |
| P2 | The six pumps that run every day (PU1, 2, 4, 7, 8, 10) have their flow covered in all three modes at 1% | 0.8 |
| P3 | At least 8 of the 12 pressures are covered, mix 1% | 0.6 |
| P4 | At 1%, slow nudges cover at least 4 of the 7 tank levels, fast ones at most 2 | 0.55 |
| P5 | With fast 1% nudges, one hour is enough for those six flows in at least 90% of the hours in which the pump runs throughout | 0.6 |
| P6 | R2 raises an alarm on at least 95% of A1's windows on those six flows, but on at most 20% of A2's | 0.6 |
| P7 | R1 raises an alarm on A1 at most 5 points more often than on honest windows | 0.7 |
| P8 | **What beats it:** A6, A7 with 12 hours, and A8 pass in at least 90% of the windows that honest readings pass, on those six flows, mix 1% | 0.8 |
| P9 | A7 with 2 hours passes at least 90% of them against fast nudges, and at most 50% against slow ones | 0.5 |
| P10 | A5 passes in at most 0.15% of windows, fast 1% | 0.75 |
| P11 | Cost of mix 1% against none, with the same demand: energy within 0.5%, pump starts within 10%, lowest pressure at any customer not more than 1 m lower | 0.6 |
| P12 | With three times the sensor noise the six flows stay covered | 0.7 |
| P13 | With d = 0 nothing is proven live: at most 0.3% of windows pass | 0.9 |
| P14 | Two runs give the same digest. Each of at least 10 broken copies changes a registered outcome or a self-test, and an unchanged copy does not | 0.7 |
| P15 | **Left unrun (M15):** attackers written by someone else, unseen by me, and a real pump | |

**What would refute the defense:** a recording that passes clearly more often than once in 1,000 (P1), or a free rival that also stops A2 (P6).

## Anti-vacuity (M3)

P13 is the null: without nudges it must prove nothing. A3 must fail. The rivals must be able to raise an alarm (A1) and to stay quiet (honest windows).
With the true key swapped for a wrong one (`--sabotage`), the honest windows must stop passing and the run must exit 1.

## Pre-mortem

1. *The test passes recordings because the on and off times leak the nudges.* P1 over 40 months would show it.
2. *It works on flows only, which are the easy part.* The map lists all 31 sensors, the standby pumps included, whose flow is always zero.
3. *The free check is just as good.* Then the result is that nobody needs the nudges, and it is reported that way.
4. *A mistake in the attackers makes the defense look good.* A6 must win. If the strongest attacker loses, the attacker is broken.

## Trigger table (M16)

| Trigger | Answer |
|---|---|
| Feasibility | **Yes,** see Exploration |
| Noise | **Yes:** seeded; the same seed gives the same run (P14) |
| Statistics | **Yes:** P1 expects 0.1%. With about 30,000 windows an attacker, 0.15% is more than two standard errors above it. Windows of one month share a plant, so this is a rough guide |
| Evidence | No |
| Independence | None claimed for the test, the attackers and the rivals: one author. The plant and the network are other people's |
| External | **Yes:** EPANET (MIT) and C-Town (MIT) are fetched at pinned commits, not copied here |
| Device | **Yes:** Linux container only. NOT VALIDATED on the S25 |
| Verdict code | **Yes:** a sensor that does not answer is "cannot tell", never "live"; broken copies in P14 |
| Exploration | **Yes.** Seen before this was written: the network file; one 7-day run without nudges (which pumps run, tank ranges); one 7-day run with 1% fast nudges (each pump's flow moves by about 3%, energy unchanged). Seed 1, not used again. No pressure or tank answer was looked at |
| Method comparison | No |
| People's data | No |
| Design | **Yes:** a simulation experiment. It supports statements about this network under these assumptions, and nothing about a real plant |
| Held-out | **Yes:** choices are made on days 3 to 16, judged on days 17 to 44, in every run |
| Generated inputs | **Yes:** a plot of one day, live and recorded, is looked at before the results are believed |

Provenance: Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Human validation: not performed.

---

## Amendment 1 (2026-12-23, after building, before any registered month was run)

Everything below was decided on the throwaway seed 1 (one month at a time, mix and fast 1%). No registered seed has been used.

1. **Quick changes only, and only between switches.** A pump that starts moves its flow by 35 L/s, a nudge by about half a litre. So the test compares reading and
   nudges within stretches in which no pump and no valve was switched. The plant knows its own orders.
2. **How the calibration chooses.** A candidate (pump, kind of answer, filter, sign) is scored by how far the true nudges stand out from 60 other draws,
   averaged over all 14 days, with 0 for a day on which the pump ran less than an hour. My first rule, the highest average correlation, picked a pump that
   runs 1% of the time.
3. **"Cannot tell":** the sensor's pump ran less than an hour in the window. Pass rates are taken over the windows in which a verdict was possible, which is the
   stricter reading of P1, P10 and P13.
4. **P5 cannot hold, and I should have seen it.** An hour of fast nudges is 12 coin flips, so there are only 4,096 possible secrets. With 999 other draws,
   one of them is the same as the true one in about 22% of the hours, and a tie is not "live". So at most about 78% can pass. P5 stays as registered.
   Two hours are reported next to it, marked as not registered.
5. **P14** uses one month (seed 301) and these limits: live flows pass at least 95%, each recording and A5 at most 1%, A6 at least 80% of what honest readings
   pass, at most 1% without nudges, and "cannot tell" exactly when it should be.

What the throwaway month showed, so that nobody takes the registered run for a surprise: the six daily flows and most pressures were proven live, no tank
level was, and the recordings failed.

## Amendment 2 (2026-12-23, still before any registered month was run)

The plot promised under "Generated inputs" showed that something was wrong: for 55 minutes the nudge flipped and the live flow did not move. The network's
own rules ("pump on while the tank is below 3 m") fire at every step and set the speed back to exactly 1. In a 3-day check only 119 of PU1's 864 nudges
reached the pump. Now the rules switch a pump on at its nudged speed, and the driver stops with an error if any running pump does not have the speed it
was given. A pump therefore carries its nudge from the moment it starts. Everything else is as registered.

## Amendment 3 (2026-12-23, after the registered run; written before the run it is about)

**Why.** GitHub's check of this pull request went red. A broken copy that was caught here survived there, and some percentages differed by a tenth. Tried
here, one change at a time, on one month: five settings of numpy's matrix library give identical verdicts. EPANET built with other compiler flags does not:
a pump switches at another moment, and the honest readings pass 413 times instead of 411. So a digest repeats only with the same build of EPANET.

**P16, a second machine.** GitHub's runner builds EPANET with its own, newer compiler and repeats everything registered (`run.py --part guarantee` and
`--part map`, the repaired judge). I predict:

- (a) P1 holds again: at most 0.15% of recorded days pass;
- (b) P2 to P13 get the same verdicts as in the registered run. The only one near its line is P3, 7 of the 8 pressures it needed;
- (c) the digests differ from mine.

`same_verdicts.py` compares the two outputs and fails the check if a verdict differs or is missing. This is another machine, not another person: the label
stays SELF-TESTED.

**The broken copy.** A frozen reading that wins by rounding does so about once in 1,600 days, so a month showed it only by luck. The check now also plays frozen
readings against one other draw instead of 999: with the hole put back they win about half of 868, with the repair none.

Provenance: Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Human validation: not performed.
