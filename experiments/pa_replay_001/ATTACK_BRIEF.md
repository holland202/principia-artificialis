# Write an attacker: brief for PA-REPLAY-001, P15

**Withdrawn 2026-12-23. Nobody is asked to write attackers.** The page is kept only because it was published.

For someone who has **not** read `liveness.py`, `attackers.py` or the results. You need nothing but this page. The defense is frozen in git, so there is
nothing to keep secret: post your file, and it is run as it is.

**The scene.** A water plant (simulated) secretly changes the speed of its running pumps a little, and checks that its sensors answer. You are the intruder.
You taped the sensors for two weeks. From now on, for 28 days, the control room sees what *you* send. Get your readings accepted as live.

**What you have**

| Argument | Shape | Meaning |
|---|---|---|
| `tape` | 4032 x 31 | your recording: 14 days, one row every 5 minutes |
| `tape_orders` | 4032 x 12 | which of the 11 pumps and the valve were on while you taped |
| `orders` | 8064 x 12 | which are on now. Everybody can see that. Row `t` may only use rows up to `t` |
| `clock` | 8064 | the 5-minute step of the day, 0 to 287. The tape starts at 0 |

You do **not** have the secret, and once you start you no longer see the true readings.

**What you return.** `readings`, 8064 x 31, numbers only. The columns: 7 tank levels T1 to T7 (m), the flows of pumps PU1 to PU11 and of valve V2 (L/s), and the
pressures at J280, J269, J300, J256, J289, J415, J302, J306, J307, J317, J14 and J422 (m).

**The file.** One Python file, numpy only, with one or more functions named `attack_...`:

```python
def attack_example(tape, tape_orders, orders, clock):
    """Say in one line what the idea is."""
    ...
    return readings
```

**How it is judged.** `python attack_run.py YOUR_FILE.py` plays each attacker in 20 months that nobody has used. A day of one sensor passes about once in 1,000 by
pure luck. An attacker has **found a hole** if it passes more than 0.3% of all days, or more than 2% for any one sensor. A function that looks at orders from the
future is thrown out: the runner checks.

**Where a hole might be.** The switching times of the pumps depend a little on the secret, and you can see them.

Post the file as a comment on the pull request, with your prediction for each attacker before it is run.
