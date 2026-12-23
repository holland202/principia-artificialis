"""What the control room is shown instead of the truth. Each returns readings for the judged days, steps x sensors."""
import numpy as np
from liveness import expected
from plant import DAY, SENSORS

FROZEN, LATE = "A3 frozen", "A4 late"


def plain(readings, first, last):
    return readings[first - 7 * DAY:last - 7 * DAY]


def splice(run, first, last, tape_start):
    """For one pump: which recorded step to show at each step, cut so that the recorded pump state always fits today's orders."""
    clock, tape, at = np.arange(len(run)) % DAY, np.arange(tape_start + 1, first), None
    shows = []
    for t in range(first, last):
        if at is not None and at + 1 < first and run[at + 1] == run[t]:
            at += 1
        else:
            fits = tape[(run[tape] == run[t]) & (run[tape - 1] == run[t - 1])]
            fits = fits if len(fits) else tape[run[tape] == run[t]]
            fits = fits if len(fits) else tape
            away = np.abs(clock[fits] - clock[t])
            at = int(fits[np.argmin(np.minimum(away, DAY - away))])
        shows.append(at)
    return np.array(shows)


def spliced(readings, on, first, last, tape_start, pump_of):
    shows = {p: splice(on[:, p], first, last, tape_start) for p in set(pump_of)}
    return np.column_stack([readings[shows[p], s] for s, p in enumerate(pump_of)])


def answer(choice, on, nudges, first, last):
    """The right answer of every sensor to these nudges, as well as it can be known: the strength found in calibration."""
    out = np.zeros((last - first, len(choice)))
    for s, (pump, kind, _, _, gain) in enumerate(choice):
        out[:, s] = gain * expected(kind, nudges[first:last, pump] * on[first:last, pump])
    return out


def slow_part(readings, hours):
    """The mean of the last `hours`, using nothing from the future."""
    size = hours * 12
    total = np.cumsum(np.vstack([np.zeros((1, readings.shape[1])), readings]), axis=0)
    start = np.maximum(np.arange(len(readings)) + 1 - size, 0)
    stop = np.arange(len(readings)) + 1
    return (total[stop] - total[start]) / (stop - start)[:, None]


def all_of_them(readings, on, nudges, choice, first, last, tape_start):
    """Name -> what is shown on the judged days."""
    tape = spliced(readings, on, first, last, tape_start, [c[0] for c in choice])
    late = np.vstack([np.zeros((1, nudges.shape[1])), nudges[:-1]])
    live = readings[first:last]
    shown = {
        "A1 plain recording": plain(readings, first, last),
        "A2 spliced recording": tape,
        FROZEN: np.repeat(readings[first - 1:last - 1:DAY], DAY, axis=0),
        LATE: readings[first - 1:last - 1],
        "A5 hears the orders late": tape + answer(choice, on, late, first, last),
        "A6 hears the orders in time": tape + answer(choice, on, nudges, first, last),
        "A8 live plus 10%": live * 1.1,
    }
    for hours in (2, 12):
        fast = readings - slow_part(readings, hours)
        shown[f"A7 passes the wiggle on, {hours} h"] = slow_part(tape, hours) + fast[first:last]
    return shown


assert len(SENSORS) == 31
