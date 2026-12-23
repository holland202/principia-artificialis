"""The two free checks: does the reading look normal (R1), and does it follow the pump's switch (R2)?"""
import numpy as np
from plant import DAY


class LooksNormal:
    def fit(self, readings, first, days):
        week = readings[first:first + days * DAY].reshape(days, DAY, -1)
        self.usual = np.median(week, axis=0)
        self.limit = 1.1 * np.abs(week - self.usual).max(axis=(0, 1))
        return self

    def alarm(self, window):
        return (np.abs(window - self.usual) > self.limit).any(0)


class FollowsSwitch:
    """Correlation between the reading (or its steps, for a tank) and the pump's on and off orders."""

    @staticmethod
    def match(window, run):
        """sensors x 2: raw readings, and steps. nan when the pump did not switch."""
        out = np.full((window.shape[1], 2), np.nan)
        for kind, (y, x) in enumerate(((window, run), (np.diff(window, axis=0), run[:-1]))):
            x = x - x.mean()
            y = y - y.mean(0)
            size = np.sqrt((x @ x) * (y * y).sum(0))
            if x @ x > 0:
                out[:, kind] = np.divide(x @ y, size, out=np.zeros(len(size)), where=size > 1e-12)
        return out

    def fit(self, readings, on, first, days):
        starts = range(first, first + (days - 1) * DAY + 1, DAY // 2)
        found = np.array([[self.match(readings[a:a + DAY], on[a:a + DAY, p].astype(float)) for a in starts] for p in range(on.shape[1])])
        switched = ~np.isnan(found[:, :, 0, 0])
        mean = np.array([np.nanmean(found[p], axis=0) if switched[p].any() else np.zeros(found.shape[2:]) for p in range(on.shape[1])])
        self.choice = []
        for s in range(readings.shape[1]):
            p, kind = np.unravel_index(np.argmax(np.abs(mean[:, s])), mean[:, s].shape)
            sign = np.sign(mean[p, s, kind])
            lowest = np.nanmin(found[p, :, s, kind] * sign) if sign else -1
            self.choice.append((int(p), int(kind), float(sign), 0.9 * float(lowest)))
        return self

    def alarm(self, window, on):
        """True, False, or None when the pump did not switch or the sensor never followed it."""
        found = {}
        out = []
        for s, (p, kind, sign, limit) in enumerate(self.choice):
            if p not in found:
                found[p] = self.match(window, on[:, p].astype(float))
            value = found[p][s, kind] * sign
            out.append(None if np.isnan(value) or limit <= 0 else bool(value < limit))
        return out
