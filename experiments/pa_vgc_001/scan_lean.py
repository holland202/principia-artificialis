#!/usr/bin/env python3
"""PA-VGC-001: what can be read off OpenAI's cosmic censorship files without running Lean.

  python scan_lean.py PATH        PATH is a clone of https://github.com/openai/math at the commit in PIN
  python scan_lean.py PATH OTHER  the same, compared with OTHER, a clone of https://github.com/DigitalMeatbag/cosmic-censorship-validation
  python scan_lean.py --selftest  twelve planted cases, no clone needed. Exit 1 if one is judged wrongly
  python scan_lean.py --sabotage  the same with the search for gaps switched off. Must exit 1

The clone, without the other 380 result families (about 470 MB):
  git clone --filter=blob:none --no-checkout https://github.com/openai/math && cd math
  git sparse-checkout set --no-cone '/*.md' '/preprints/Vacuum-gravitational-collapse-*/' '/lean/*' '!/lean/OAI/*' '/lean/OAI/MathematicalPhysics/VacuumCollapse/'
  git checkout a2bbc6fd79ca59f967fa6599169d1e688ca75185

This is a scan of text. It shows that no file contains an open gap. It cannot show that the proof is right: only Lean's kernel can
accept a proof, and that was NOT RUN here. Standard library; pdfinfo is used for the page count if it is installed.
"""
import collections
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PIN = 'a2bbc6fd79ca59f967fa6599169d1e688ca75185'
FAMILY = 'OAI.MathematicalPhysics.VacuumCollapse'
MAIN = ('CosmicCensorship', FAMILY + '.CosmicCensorship.CosmicCensorship', ['cosmicCensorship'])
REST = (('CauchyHorizonBranching', FAMILY + '.CosmicCensorship.CauchyHorizonBranching', ['fullyVisibleBranching', 'branchingThroughCreases']),
        ('AntiDeSitterCosmicCensorship', FAMILY + '.SmoothBranching.AntiDeSitterCosmicCensorship', ['nonResidual']),
        ('VacuumWaveFocusing', FAMILY + '.LightFocusing.VacuumWaveFocusing', ['vacuumWaveFocusing']),
        ('StableNakedSingularities', FAMILY + '.StableAttractors.StableNakedSingularities', ['stableNakedSingularities']),
        ('MultipleVacuumSingularities', FAMILY + '.StableAttractors.MultipleVacuumSingularities', ['multipleVacuumSingularities']),
        ('BlackHoleFormation', FAMILY + '.BlackHoleFormation.BlackHoleFormation', ['twoThresholds']))
READ = ('ComparatorChallenges/CosmicCensorship.lean', 'ComparatorChallenges/CosmicCensorship.json', MAIN[1].replace('.', '/') + '.lean', 'lean-toolchain', 'lake-manifest.json')
GAPS = {'sorry': r'\bsorry\b', 'admit': r'(?:^|[;>·({⟨]|\bby\b)\s*admit\s*(?=$|[;)⟩}|])', 'axiom': r'^\s*(?:private\s+|protected\s+)?axiom\b',
        'native_decide': r'\bnative_decide\b|\bofReduceBool\b', 'kernel switched off': r'skipKernelTC', 'code swapped': r'\bimplemented_by\b|@\[extern'}
IMPORT = re.compile(r"^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?([\w.'«»]+)")
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|--[^\n]*|/-|-/', re.S)


def code_only(text):
    """The text without comments and strings, line breaks kept. Comments in Lean can be nested."""
    out, depth, at = [], 0, 0
    for m in TOKEN.finditer(text):
        part, token = text[at:m.start()], m.group(0)
        out.append(part if depth == 0 else '\n' * part.count('\n'))
        if token == '/-':
            depth += 1
        elif token == '-/':
            depth = max(0, depth - 1)
        else:                                           # a string or a comment to the end of the line
            out.append('\n' * token.count('\n'))
        at = m.end()
    rest = text[at:]
    out.append(rest if depth == 0 else '\n' * rest.count('\n'))
    return ''.join(out)


def gaps(text, blind=False):
    if blind:
        return collections.Counter()
    found = collections.Counter({k: len(re.findall(r, text, re.M)) for k, r in GAPS.items()})
    if +found:                                          # only then is it worth taking the comments out
        found = collections.Counter({k: len(re.findall(r, code_only(text), re.M)) for k, r in GAPS.items()})
    return +found


def imports(text):
    got, depth = [], 0
    for line in text.splitlines():
        s = line.strip()
        if depth or s.startswith('/-'):
            depth += s.count('/-') - s.count('-/')
            continue
        if not s or s.startswith('--') or s in ('module', 'prelude'):
            continue
        m = IMPORT.match(line)
        if not m:
            break
        got.append(m.group(1))
    return got


def needed(lean, start, blind=False):
    """Every file of the collection that the module `start` rests on, directly or not."""
    seen, outside, missing, todo = {}, set(), set(), [start]
    lines, found = 0, collections.Counter()
    while todo:
        m = todo.pop()
        if m in seen or m in missing:
            continue
        if not m.startswith('OAI'):
            outside.add(m.split('.')[0])
            continue
        p = lean / (m.replace('.', '/') + '.lean')
        if not p.exists():
            missing.add(m)
            continue
        text = p.read_text(encoding='utf-8')
        seen[m] = True
        lines += text.count('\n')
        found += gaps(text, blind)
        todo += imports(text)
    return {'names': set(seen), 'files': len(seen), 'lines': lines, 'outside': sorted(outside), 'missing': sorted(missing), 'gaps': found}


def statement(text, name):
    """The theorem from its name to ':= by', spaces evened out."""
    m = re.search(r'\btheorem\s+' + name + r'\b(.*?):=\s*by\b', text, re.S)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else None


def report(root, other=None):
    lean, ok, behind_main = root / 'lean', True, set()
    head = subprocess.run(['git', '-C', str(root), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    print(f'commit {head}: {"the pinned one" if head == PIN else "NOT the pinned one"}')
    ok &= head == PIN
    readme, history = ((root / f).read_text(encoding='utf-8') for f in ('README.md', 'history.md'))
    print('OpenAI counts', ' and '.join(re.search(r'contains (\d+ manuscripts) organized into (\d+ families)', readme).groups()))
    day = history.split('## December 31, 2026')[1].split('\n## ')[0]
    print(f'papers listed as new on December 31, 2026: {len(re.findall(r"(?m)^- .", day))}')
    review = re.search(r'(?m)^review:\n\s+status: (\w+)', (lean / 'formalization.yaml').read_text(encoding='utf-8')).group(1)
    print(f'review status in OpenAI\'s own catalogue of formal proofs: {review}')
    papers = sorted((root / 'preprints').glob('Vacuum-gravitational-collapse-*/paper.pdf'), key=lambda p: ['I', 'II', 'III', 'IV', 'V', 'VI'].index(p.parent.name.split('-')[3]))
    if shutil.which('pdfinfo'):
        pages = [int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', str(p)], capture_output=True, text=True).stdout).group(1)) for p in papers]
        print(f'pages of the {len(papers)} papers: {" + ".join(map(str, pages))} = {sum(pages)}')
    else:
        print('pages: NOT COUNTED, pdfinfo is not installed')

    print('\nfiles behind each formal statement')
    for name, module, theorems in (MAIN, *REST):
        challenge = (lean / 'ComparatorChallenges' / f'{name}.lean').read_text(encoding='utf-8')
        solution = (lean / (module.replace('.', '/') + '.lean')).read_text(encoding='utf-8')
        allowed = re.search(r'"permitted_axioms":\s*\[(.*?)\]', (lean / 'ComparatorChallenges' / f'{name}.json').read_text(encoding='utf-8'), re.S).group(1)
        r = needed(lean, module)
        behind_main = behind_main or r['names']
        same = [statement(challenge, t) is not None and statement(challenge, t) == statement(solution, t) for t in theorems]
        good = all(same) and not r['gaps'] and not r['missing']
        ok &= good
        print(f'  {name}: {len(theorems)} theorem{"s" if len(theorems) > 1 else ""}, {r["files"]} files, {r["lines"]} lines, rests on {" and ".join(r["outside"])}; '
              f'gaps {dict(r["gaps"]) or "none"}; missing files {len(r["missing"])}; same words in statement and proof file: {"yes" if all(same) else "NO"}; '
              f'allowed axioms: {", ".join(re.findall(r"[\w.]+", allowed))}')
    folder = [p for p in (lean / FAMILY.replace('.', '/')).rglob('*.lean')]
    print(f'  the whole folder: {len(folder)} files, {sum(p.read_text(encoding="utf-8").count(chr(10)) for p in folder)} lines')

    print('\nsha256 of what was read')
    for f in READ:
        print(f'  {hashlib.sha256((lean / f).read_bytes()).hexdigest()}  lean/{f}')
    print('  Lean version: ' + (lean / 'lean-toolchain').read_text().strip())
    if other:
        theirs = {x.strip() for x in (other / 'environment/CosmicCensorship-4295-static-imports.txt').read_text(encoding='utf-8').splitlines() if x.strip()}
        words = (other / 'environment/pinned-sha256.txt').read_text(encoding='utf-8') + (other / 'environment/trusted-challenge-provenance.json').read_text(encoding='utf-8')
        agree = [hashlib.sha256((lean / f).read_bytes()).hexdigest() in words for f in READ]
        log = (other / 'logs/verify-20270101T040741Z/stdout.txt').read_text(encoding='utf-8')
        said = [s for s in ('nanoda kernel accepts the solution', 'Lean default kernel accepts the solution', 'Your solution is okay!') if s in log]
        print(f'\noutside report 1: {sum(agree)} of {len(READ)} hashes agree; its list has {len(theirs)} files, {"the same ones" if theirs == behind_main else "NOT the same ones"}')
        print('  its log says: ' + ' / '.join(said))
        ok &= all(agree) and theirs == behind_main
    print('\n' + ('nothing in the way: no gap, no missing file, every statement is the one that is proved' if ok else 'SOMETHING IS WRONG, see above'))
    return ok


def selftest(blind=False):
    cases, wrong = [], 0
    for text, want in (('theorem a : True := by\n  sorry\n', {'sorry': 1}), ('-- sorry, no\ntheorem a : True := trivial\n', {}), ('/- outer /- sorry -/ still sorry -/\ntheorem a : True := trivial\n', {}),
                       ('axiom cheat : False\n', {'axiom': 1}), ('theorem a : True := by admit\n', {'admit': 1}), ('theorem a := h.admit x\n  admit := b\n', {}),
                       ('theorem a := fun n => admit _ (h n)\n', {}), ('  | inl h => admit\n', {'admit': 1}),
                       ('theorem a : 2 + 2 = 4 := by native_decide\n', {'native_decide': 1}), ('def s := "a sorry string"\n', {})):
        cases.append((text.strip().splitlines()[0], dict(gaps(text, blind)) == want))
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / 'OAI').mkdir()
        (root / 'OAI/A.lean').write_text('/-! words\nimport OAI.Ghost\n-/\nmodule\n\npublic import OAI.B\nimport all OAI.Gone\nimport Mathlib\n\ntheorem t : True := trivial\n')
        (root / 'OAI/B.lean').write_text('import OAI.A\ntheorem b : False := by\n  sorry\n')
        r = needed(root, 'OAI.A', blind)
        cases.append(('a gap two files away, a file that is missing, a circle', (r['files'], r['missing'], r['gaps']['sorry'], r['outside']) == (2, ['OAI.Gone'], 1, ['Mathlib'])))
    a, b = 'theorem t :\n    1 < 2 := by\n  sorry', 'theorem t : 1 < 2 := by\n  norm_num'
    cases.append(('a changed statement', statement(a, 't') == statement(b, 't') and statement(a, 't') != statement(b.replace('1 < 2', '1 < 3'), 't')))
    for what, right in cases:
        wrong += not right
        print(f'{"ok   " if right else "WRONG"} {what}')
    print(f'{len(cases) - wrong} of {len(cases)} planted cases judged rightly')
    return wrong == 0


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    if sys.argv[1] in ('--selftest', '--sabotage'):
        sys.exit(0 if selftest(blind=sys.argv[1] == '--sabotage') else 1)
    sys.exit(0 if report(*map(Path, sys.argv[1:])) else 1)
