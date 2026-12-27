"""Recreate the pilot's post-hoc comparison. Run in the pilot output directory."""
from csv import DictReader
from math import sqrt
from statistics import mean, stdev

with open('raw.csv', newline='') as f:
    rows = list(DictReader(f))
if len(rows) != 600:
    raise ValueError('expected 600 pilot records')
for layout in ('uniform', 'clustered'):
    scores = {(int(r['seed']), r['mode']): int(r['found160'])
              for r in rows if r['layout'] == layout}
    if len(scores) != 300:
        raise ValueError('expected 300 unique pairs per layout')
    d = [1.25 * (scores[s, 'follow'] - scores[s, 'avoid']) for s in range(100)]
    m = mean(d)
    h = 1.96 * stdev(d) / sqrt(len(d))
    print(layout, 'post hoc follow minus avoid (percentage points):', m, m-h, m+h)
