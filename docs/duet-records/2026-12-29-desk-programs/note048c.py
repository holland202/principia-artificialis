# note 048, door 048-c: how many steps until the phone reaches 42.0 C? EXPLORATORY. numpy only.
import math, os, sys, time
import numpy as np
ZONE = os.environ.get("ZONE", "/sys/class/thermal/thermal_zone0/temp")
ETA, T0, T_STOP, PERIOD, MAX = 2.0, 38.5, 42.0, 0.1, 3000   # 0.1 s a step: our choice, note 048 does not say
mode = sys.argv[1] if len(sys.argv) > 1 else "phone"

def temp(i):
    if mode == "flat": return 41.1                      # control: must never stop
    if mode == "ramp": return 41.0 + 0.01 * i           # control: must stop at step 100
    raw = float(open(ZONE).read())
    return raw / 1000 if abs(raw) > 1000 else raw

try:
    temp(0)
except (OSError, ValueError) as e:
    print("NO SENSOR:", e, "- nothing measured"); sys.exit(2)
rng = np.random.default_rng(42); truth = rng.normal(0, 1, 64); truth /= np.linalg.norm(truth)
q = np.random.default_rng(42).normal(0, 0.5, 64); p = np.zeros(64); dt, noise = 0.01, 0.1
start, stopped, seen = time.time(), None, []
for i in range(MAX):
    T = temp(i); seen.append(T)
    if T >= T_STOP - 1e-9: stopped = i; break
    a = 1.0 if T <= T0 else math.exp(-ETA * (T - T0))
    d = q - truth; r = np.linalg.norm(d) + 1e-9
    F = -(d + (noise * 4 * np.pi / r) * d * np.cos(4 * np.pi * r)) * a
    p = p + dt * F; q = q + dt * p                      # both half kicks use the same force, as in note 048
    if i % 300 == 0: print(f"step {i:4d}  T={T:.2f}  a={a:.4f}", flush=True)
    if mode == "phone": time.sleep(max(0, start + (i + 1) * PERIOD - time.time()))
end = f"STOPPED at step {stopped}" if stopped is not None else f"NOT STOPPED in {MAX} steps"
print(f"{end} | {time.time() - start:.0f} s | T first {seen[0]:.2f} min {min(seen):.2f} max {max(seen):.2f}")
