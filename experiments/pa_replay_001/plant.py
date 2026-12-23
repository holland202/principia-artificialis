"""The plant: EPANET moves the water, on the public C-Town network. Nothing here is a model of mine except the noise.

EPANET and the network are fetched at pinned commits into a cache folder and built with the C compiler. Needs git, gcc (or clang) and numpy.
"""
import ctypes as C
import hashlib
import os
import subprocess

import numpy as np

EPANET = ("https://github.com/OpenWaterAnalytics/EPANET", "v2.3.5", "444725fbf16ab28b0470ef0ed281dc4849d49583")
NETWORK = ("https://github.com/rtaormina/epanetCPA", "85f4d9d", "ctown_map.inp", "1f190279f9cc150549b0f870db732f1e6092a919a7a0b9c8b2082336d906b96a")
DAY = 288  # steps of 5 minutes
TANKS = [f"T{k}" for k in range(1, 8)]
PUMPS = [f"PU{k}" for k in range(1, 12)]
PRESSURES = ["J280", "J269", "J300", "J256", "J289", "J415", "J302", "J306", "J307", "J317", "J14", "J422"]
SENSORS = [f"L_{t}" for t in TANKS] + [f"F_{p}" for p in PUMPS + ["V2"]] + [f"P_{j}" for j in PRESSURES]
DEMAND_NOISE, DEMAND_MEMORY = 0.05, 0.8
PRESSURE, FLOW, STATUS, SETTING, ENERGY = 11, 8, 11, 12, 13


def fetch(cache):
    """Return (library, network file), building them on first use."""
    os.makedirs(cache, exist_ok=True)
    library, network = os.path.join(cache, "libepanet.so"), os.path.join(cache, NETWORK[2])
    quiet = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    if not os.path.exists(library):
        source = os.path.join(cache, "epanet")
        subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", EPANET[1], EPANET[0], source], check=True, env=quiet, stderr=subprocess.DEVNULL)
        head = subprocess.run(["git", "-C", source, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        if head != EPANET[2]:
            raise SystemExit(f"EPANET {EPANET[1]} is now {head}, not the pinned commit")
        files = [os.path.join(source, "src", f) for f in sorted(os.listdir(os.path.join(source, "src"))) if f.endswith(".c")]
        subprocess.run([os.environ.get("CC", "gcc"), "-O2", "-shared", "-fPIC", "-w", f"-I{source}/include", f"-I{source}/src", "-o", library, *files, "-lm"],
                       check=True)
    if not os.path.exists(network):
        source = os.path.join(cache, "network")
        subprocess.run(["git", "clone", "-q", NETWORK[0], source], check=True, env=quiet)
        text = subprocess.run(["git", "-C", source, "show", f"{NETWORK[1]}:{NETWORK[2]}"], check=True, capture_output=True).stdout
        with open(network, "wb") as handle:
            handle.write(text)
    with open(network, "rb") as handle:
        if hashlib.sha256(handle.read()).hexdigest() != NETWORK[3]:
            raise SystemExit("the network file is not the pinned one")
    return library, network


class Epanet:
    def __init__(self, library, network):
        self.lib = C.CDLL(library)
        self.check(self.lib.ENopen(network.encode(), b"/dev/null", b""))

    @staticmethod
    def check(code):
        if code > 100:  # up to 100 are warnings
            raise RuntimeError(f"EPANET error {code}")

    def index(self, kind, name):
        found = C.c_int()
        self.check(getattr(self.lib, f"ENget{kind}index")(name.encode(), C.byref(found)))
        return found.value

    def count(self, what):
        found = C.c_int()
        self.check(self.lib.ENgetcount(what, C.byref(found)))
        return found.value

    def everything(self, kind, what, size):
        values = (C.c_float * size)()
        self.check(getattr(self.lib, f"ENget{kind}values")(what, values))
        return np.frombuffer(values, dtype=np.float32).astype(float)


def run(files, days, seed, nudges, size):
    """One plant for `days` days. `nudges` is steps x pumps with values from -1 to 1; `size` is how much of the speed they move.

    Returns the true values of all sensors, which pumps ran, the state of every pump and of the valve, and what it cost.
    """
    steps, rng = days * DAY, np.random.default_rng([seed, 1])
    en = Epanet(*files)
    lib, check = en.lib, en.check
    check(lib.ENsettimeparam(0, C.c_long(steps * 300)))
    nodes, links = en.count(0), en.count(2)
    tanks = np.array([en.index("node", t) for t in TANKS]) - 1
    pumps = np.array([en.index("link", p) for p in PUMPS]) - 1
    flows = np.append(pumps, en.index("link", "V2") - 1)
    pressures = np.array([en.index("node", j) for j in PRESSURES]) - 1
    customers = en.everything("node", 1, nodes) > 0
    patterns = []
    for k in range(1, en.count(3) + 1):
        length, value = C.c_int(), C.c_float()
        check(lib.ENgetpatternlen(k, C.byref(length)))
        row = []
        for q in range(1, length.value + 1):
            check(lib.ENgetpatternvalue(k, q, C.byref(value)))
            row.append(value.value)
        patterns.append(row)
    rules = []  # the network's own "pump on below this level" rules: each sets the speed anew every step, so each must know today's nudge
    for k in range(1, en.count(5) + 1):
        kind, link, node = C.c_int(), C.c_int(), C.c_int()
        setting, level = C.c_float(), C.c_float()
        check(lib.ENgetcontrol(k, C.byref(kind), C.byref(link), C.byref(setting), C.byref(node), C.byref(level)))
        if link.value - 1 in pumps and setting.value != 0:
            rules.append((k, kind.value, int(np.flatnonzero(pumps == link.value - 1)[0]), node.value, level.value))
    shocks = rng.normal(0, DEMAND_NOISE * (1 - DEMAND_MEMORY ** 2) ** 0.5, (steps + 1, len(patterns)))
    drift = np.zeros(len(patterns))
    true, on, orders = np.zeros((steps, len(SENSORS))), np.zeros((steps, len(PUMPS)), bool), np.zeros((steps, len(PUMPS) + 1), bool)
    energy, starts, lowest, before = 0.0, 0, np.inf, None
    check(lib.ENopenH())
    check(lib.ENinitH(0))
    now, ahead, coming, speed = C.c_long(), C.c_long(), 0, np.ones(len(PUMPS))
    while True:
        if coming % 300 == 0:
            at = coming // 300
            drift = DEMAND_MEMORY * drift + shocks[at]
            for k, row in enumerate(patterns):
                hour = (coming // 3600) % len(row)
                check(lib.ENsetpatternvalue(k + 1, hour + 1, C.c_float(max(0.0, row[hour] * (1 + drift[k])))))
            if at < steps:
                speed = 1 + size * nudges[at]
                for k in np.flatnonzero(en.everything("link", STATUS, links)[pumps] > 0):
                    check(lib.ENsetlinkvalue(int(pumps[k]) + 1, SETTING, C.c_float(speed[k])))
                for number, kind, k, node, level in rules:
                    check(lib.ENsetcontrol(number, kind, int(pumps[k]) + 1, C.c_float(speed[k]), node, C.c_float(level)))
        check(lib.ENrunH(C.byref(now)))
        ran = en.everything("link", STATUS, links)[pumps] > 0
        if not np.allclose(en.everything("link", SETTING, links)[pumps][ran], speed[ran], atol=1e-6):
            raise RuntimeError(f"a nudge did not reach its pump at {now.value} s")
        if now.value % 300 == 0 and now.value // 300 < steps:
            at = now.value // 300
            pressure, flow = en.everything("node", PRESSURE, nodes), en.everything("link", FLOW, links)
            orders[at] = en.everything("link", STATUS, links)[flows] > 0
            state = on[at] = ran
            true[at] = np.concatenate([pressure[tanks], flow[flows], pressure[pressures]])  # a tank's level is the pressure at its floor, in m
            energy += en.everything("link", ENERGY, links)[pumps].sum() / 12  # kW for 5 minutes, in kWh
            starts += 0 if before is None else int((state & ~before).sum())
            before = state
            if at >= 2 * DAY:
                lowest = min(lowest, pressure[customers].min())
        check(lib.ENnextH(C.byref(ahead)))
        if ahead.value <= 0:
            break
        coming = now.value + ahead.value
    lib.ENcloseH()
    lib.ENclose()
    return dict(true=true, on=on, orders=orders, energy=energy, starts=starts, lowest=float(lowest))


def measure(true, seed, scale=1.0):
    """What the sensors say: the truth plus their noise."""
    noise = np.random.default_rng([seed, 2]).normal(0, scale, true.shape)
    spread = np.array([0.01] * 7 + [0.0] * 12 + [0.1] * 12)
    out = true + noise * spread
    out[:, 7:19] += noise[:, 7:19] * 0.005 * np.abs(true[:, 7:19])
    return out
