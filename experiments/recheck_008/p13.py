#!/usr/bin/env python3
"""RECHECK-008, note 060's P13: how many of the 91 sites does a run without arguments reach, and why the phone said 25.

The target reads the phone's temperature and stops before its first cycle at 48 degrees or more. This gives the pinned
target a made-up temperature and counts with the instrument that was committed for P13, scripts/note060_reference.py.
The cool run is cut to 40 cycles here; the registered run (no arguments, 500 cycles) is in results/recheck_008/p13_registered.txt.
Usage: python experiments/recheck_008/p13.py PATH/TO/sovereign-suite/tools/calibrate_governance.py [--sabotage]
"""
import hashlib
import io
import contextlib
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts'))
import note060_reference as N  # noqa: E402

PIN = '88e104e95a7845837f6dc1810c1889fddf5086179d8c0791ee2fe40258b1a034'   # calibrate_governance.py at 33ad55e
ZONES = '"/sys/class/thermal"'
path = next(a for a in sys.argv[1:] if not a.startswith('-'))
sab = '--sabotage' in sys.argv
with open(path, encoding='utf-8') as f:
    src = f.read()
if hashlib.sha256(src.encode()).hexdigest() != PIN or src.count(ZONES) != 1:
    sys.exit('not the pinned file')


def count(celsius, args):
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'thermal_zone0'))
        with open(os.path.join(d, 'thermal_zone0', 'temp'), 'w') as f:
            f.write(str(celsius * 1000))
        copy = os.path.join(d, 'calibrate_governance.py')
        with open(copy, 'w', encoding='utf-8') as f:
            f.write(src.replace(ZONES, repr(d)))      # one word on one line, no line or site moves
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            n = N.measure(copy, args)
        text = out.getvalue()
        return n[0], n[1], 'THERMAL ABORT' in text


SHORT = ['--cycles', '40']
hot, cool = count(40 if sab else 50, SHORT if sab else []), count(40, SHORT)
print(f'at {40 if sab else 50} degrees, {"40 cycles" if sab else "no arguments"}: {hot[0]} sites, '
      f'{hot[1] if hot[1] < 41 else "more than 40"} reached, stopped by the heat: {hot[2]}')
print(f'at 40 degrees, 40 cycles: {cool[0]} sites, {cool[1] if cool[1] < 41 else "more than 40"} reached, '
      f'stopped by the heat: {cool[2]}')
ok = hot == (91, 25, True) and cool[0] == 91 and cool[1] > 40 and not cool[2]
print('PASS' if ok else 'FAIL', '- 25 is the count of a run that the heat stopped before its first cycle')
sys.exit(0 if ok else 1)
