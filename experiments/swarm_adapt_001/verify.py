"""SWARM-ADAPT-001, the front door: walks both panels again, compares every stored file with the fresh one, and only then lets score.py judge.

  python experiments/swarm_adapt_001/verify.py results/swarm_adapt_001/registered      numpy and a C compiler, about a minute

Exit 0: the stored files are what the frozen programs give, and the verdicts follow from them. Exit 1: they are not, and no verdict is printed.
Written after ChatGPT's audit (note swarm/chatgpt/012): score.py alone had let through 29 finds added by hand that turned a refuted prediction into a held one."""
import sys, tempfile
from pathlib import Path
import score
from score import content, must

ROOT = Path(__file__).resolve().parents[2]

def compare(stored, fresh, names=tuple(score.PINNED)):
    """Stored against fresh, byte by byte. The packed files are compared unpacked, because packing differs between machines."""
    for name in names:
        a, b = content(Path(stored) / name), content(Path(fresh) / name)
        if a == b: continue
        x, y = a.splitlines(), b.splitlines(); line = next((q for q, (u, v) in enumerate(zip(x, y), 1) if u != v), min(len(x), len(y)) + 1); raise score.Bad(f'{name}: from line {line} on not what the programs give ({len(x)} lines stored, {len(y)} fresh)')

def told(stored):
    """What was written down about the run has to name these files, and the page has to show this output."""
    lines = (Path(stored) / 'run.txt').read_text(encoding='utf-8').splitlines()
    for name, want in score.PINNED.items(): must(any(x.split()[:3] in (['out', want, name], ['out', want, name + ',']) for x in lines), f'run.txt does not name this {name}')
    said = (Path(stored) / 'score.txt').read_text(encoding='utf-8').rstrip(); must(f'```\n{said}\n```' in (ROOT / 'docs/SWARM-ADAPT-001_RESULTS.md').read_text(encoding='utf-8'), 'the results page shows another output than score.txt')

def main(stored, walk=None, judge=score.main):
    """walk and judge are there for the tests, which use small fields."""
    import panels
    try:
        for name, want in panels.FROZEN.items(): must(panels.sha((ROOT / name).read_bytes()) == want, f'{name} is not the frozen file')
        with tempfile.TemporaryDirectory() as fresh: (walk or panels.make)(fresh); compare(stored, fresh)
        told(stored)
    except (*score.BROKEN, panels.Stop) as x: return score.fail(x)
    print('FRONT DOOR: both panels walked again, all four stored files are what the frozen programs give'); return judge(stored)

if __name__ == '__main__': sys.exit(main(sys.argv[1]))
