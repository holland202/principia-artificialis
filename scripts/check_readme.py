#!/usr/bin/env python3
"""check_readme.py - do the numbers and links on the front page still agree with the files they come from?

  python scripts/check_readme.py              exit 0 if they agree, exit 1 if not
  python scripts/check_readme.py --sabotage   makes one count, one result, one link, one picture and the pasted output wrong in a copy. Must exit 1

Sources: NOTES_INDEX.md, results/NUMBER_CHECK.md, results/reference_outputs/note044.txt and the result pages named in RESULTS. The first two go
stale on their own, so run make_index.py and check_numbers.py first if notes have changed, then generate_front_page_figures.py for the pictures.
This opens no web page, runs no experiment and judges no sentence. What the page says about the swarm study comes from another repository and
is not checked here. Standard library only.
"""
import glob
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AI = re.compile(r'claude|grok|kimi|chatgpt|gpt-|perplexity|gemini|anthropic|openai|xai', re.I)


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def labels():
    """[(tier, carries a warning)] for every note, and the same as one line of text. Stops if the index contradicts itself."""
    index = read('NOTES_INDEX.md')
    notes = [(line.strip().strip('|').split(' | ')[-2].strip(), '⚠' in line) for line in index.splitlines() if re.match(r'\| #\d{3}', line)]
    count = Counter(t for t, _ in notes)
    head = {k: int(v) for k, v in re.findall(r'(Verified|Draft|Speculative|Unmapped) (\d+)', index.split('**By tier**')[1].split('\n')[0])}
    assert count == head and len(notes) == int(re.search(r'\*\*(\d+) notes indexed', index)[1]), 'NOTES_INDEX.md contradicts itself'
    return notes, ', '.join(f'{k} {count[k]} of them {sum(w for t, w in notes if t == k)} with a warning' for k in ('Verified', 'Draft', 'Speculative', 'Unmapped'))


def auc():
    """The two values that the program of note 044 prints, as printed."""
    own, other = (re.search(rf'{w} benchmark\s*: AUC = ([\d.]+)', read('results/reference_outputs/note044.txt'))[1] for w in ('SELF-generated', 'TRANSFER'))
    return own, other, f'own test {own}, different test {other}'


def facts():
    """Every number the page may use, counted from the two tables."""
    tier = {}
    for m in re.finditer(r'(?m)^\| #\d{3}(?: ⚡)? \| \[.*\]\(([^)]+)\) \| .* \| (Verified|Draft|Speculative|Unmapped) \| .* \|$', read('NOTES_INDEX.md')):
        tier[m.group(1)] = m.group(2)
    report = read('results/NUMBER_CHECK.md')
    rows = {m.group(1): tuple(map(int, m.groups()[1:])) for m in
            re.finditer(r'(?m)^\| \d{3} \| (\S+\.md)(?: \(.*\))? \| \S+ \| (\d+) \| (\d+) \| (\d+) \|$', report)}
    found, total = map(int, re.search(r'\*\*Total:\*\* (\d+) of (\d+)', report).groups())
    assert (total, found) == (sum(r[0] for r in rows.values()), sum(r[1] for r in rows.values())), 'NUMBER_CHECK.md does not add up'
    count = Counter(tier.values())
    notes, _ = labels()
    label = [rows.get(p.split('/')[-1]) for p, t in tier.items() if t == 'Verified']
    return {'notes': len(tier), 'verified': count['Verified'], 'drafts': count['Draft'], 'speculative': count['Speculative'], 'no tier': count['Unmapped'],
            'notes with a warning': sum(w for _, w in notes), 'Verified, with a warning': sum(w for t, w in notes if t == 'Verified'),
            'notes in the number check': len(rows), 'found': found, 'measured': total, 'not found': total - found,
            'not found in Verified notes': sum(r[2] for r in label if r), 'Verified, some missing': sum(1 for r in label if r and r[2]),
            'Verified, not comparable': sum(1 for r in label if not r or r[0] == 0), 'Verified, complete': sum(1 for r in label if r and r[0] and not r[2])}


ON_PAGE = ((r'\| Notes \| (\d+),', ('notes',)),
           (r'\| Labelled "Verified"[^|]*\| (\d+) \|', ('verified',)),
           (r'\| Drafts \| (\d+) \|', ('drafts',)),
           (r'\| Speculative[^|]*\| (\d+) \|', ('speculative',)),
           (r'\| No tier yet \| (\d+) \|', ('no tier',)),
           (r'\| Carry a warning[^|]*\| (\d+), and (\d+) of them are labelled "Verified" \|', ('notes with a warning', 'Verified, with a warning')),
           (r'alt="(\d+) squares, one for each note, sorted by label: (\d+) verified, (\d+) draft, (\d+) speculative, (\d+) without a label\. (\d+) squares carry a warning mark, and (\d+) of',
            ('notes', 'verified', 'drafts', 'speculative', 'no tier', 'notes with a warning', 'Verified, with a warning')),
           (r'in the (\d+) notes where this can be compared \| (\d+) of (\d+)\. The other (\d+) are listed', ('notes in the number check', 'found', 'measured', 'not found')),
           (r'(\d+) of the (\d+) numbers stand in notes labelled "Verified"', ('not found in Verified notes', 'not found')),
           (r"Of these (\d+) notes, (\d+) have at least one number that isn't found, (\d+) could not be compared and (\d+) is complete",
            ('verified', 'Verified, some missing', 'Verified, not comparable', 'Verified, complete')))

# (what the page says, the page it comes from, how it stands there)
RESULTS = (('gets 0.984', 'research_notes/note044_circularity_test.md', 'AUC 0.984'),
           ('and 0.510', 'research_notes/note044_circularity_test.md', 'AUC 0.510'),
           ('at least 0.99', 'research_notes/note044_circularity_test.md', 'C1 registered ≥ 0.99'),
           ('98 of 137,648', 'docs/PA-REPLAY-001_RESULTS.md', '98 of 137,648 recorded days passed as live'),
           ('no tank level', 'docs/PA-REPLAY-001_RESULTS.md', 'No tank level could be proven live'),
           ('8 of our 14 predictions', 'docs/PA-REPLAY-001_RESULTS.md', '8 of my 14 predictions are refuted'),
           ('29.2%', 'docs/CALC-001_RESULTS.md', 'vote, calculator                   29.2%'),
           ('26.8%', 'docs/CALC-001_RESULTS.md', 'vote                               26.8%'),
           ('600 questions', 'docs/CALC-001_RESULTS.md', 'questions 600'),
           ('-0.2 to +4.8', 'docs/CALC-001_RESULTS.md', 'interval -0.2 to +4.8'),
           ('18 tiny models', 'experiments/rmt_ih_001/RESULTS_E.md', '18 models'),
           ('All 8 predictions', 'experiments/rmt_ih_001/RESULTS_E.md', 'E1 to E8 HELD'),
           ('about 2.7 times', 'docs/NOTEBOOK-001_RESULTS.md', 'about 2.7 times their first score'),
           ('200 simulated worlds', 'docs/NOTEBOOK-001_RESULTS.md', '200 of 200 worlds'),
           ('6% to 7% less before', 'docs/NOTEBOOK-002_RESULTS.md', 'It found 6% to 7% less before the change, and still 6% to 7% less 30 days after it'),
           ('176 of 200 worlds', 'docs/NOTEBOOK-002_RESULTS.md', 'beat newcomers in 176 of 200 worlds'),
           ('2 of 6 predictions were wrong', 'docs/NOTEBOOK-002_RESULTS.md', 'VERDICT 4 of 6 as registered'),
           ('6 of 7 predictions', 'docs/NOTEBOOK-001_RESULTS.md', '6 of 7 as registered'))
SHOWN = (('figures/note_labels.png', lambda: labels()[1]), ('figures/note044_empty_score.png', lambda: auc()[2]))


def slug(heading):
    return re.sub(r'[^\w\- ]', '', re.sub(r'[*`]', '', heading).strip().lower()).replace(' ', '-')


def check(page, picture=None):
    have, bad = facts(), []
    for pattern, names in ON_PAGE:
        m = re.search(pattern, page)
        for k, name in enumerate(names):
            says = int(m.group(k + 1)) if m else None
            right = says == have[name]
            print(f'  {"ok       " if right else "DIFFERENT"} {name}: the page says {says if m else "nothing (the sentence is gone)"}, the files say {have[name]}')
            if not right:
                bad.append(name)
    for says, source, there in RESULTS:
        for where, missing in (('the page', says not in page), (source, there not in read(source))):
            if missing:
                bad.append(says)
                print(f'  DIFFERENT {says}: not found in {where}')
    print(f'  {len(RESULTS)} results looked up in the pages they come from')
    for name, now in SHOWN:
        right = now().encode() in (picture or {}).get(name, (ROOT / name).read_bytes())
        print(f'  {"ok       " if right else "STALE    "} {name} shows the numbers of today')
        if not right:
            bad.append(name)
    links = re.findall(r'\]\(([^)\s]+)\)', page) + re.findall(r'(?:src|srcset|href)="([^"]+)"', page)
    local = sorted({x for x in links if not re.match(r'[a-z]+:', x)})
    for x in local:
        path, _, anchor = x.partition('#')
        target = ROOT / (path or 'README.md')
        if not target.exists():
            bad.append(x)
            print(f'  BROKEN    {x}: no such file')
        elif anchor and anchor not in {slug(h) for h in re.findall(r'(?m)^#+\s+(.*?)\s*$', target.read_text(encoding='utf-8'))}:
            bad.append(x)
            print(f'  BROKEN    {x}: no such heading')
    print(f'  {len(local)} links inside the repository looked at; links to web pages are not opened')
    pasted = read('results/reference_outputs/note044.txt').strip() in page
    print(f'  {"ok       " if pasted else "DIFFERENT"} the pasted output is the recorded output of note044_reference.py')
    return bad + ([] if pasted else ['pasted output'])


def main():
    page, picture = read('README.md'), None
    if '--sabotage' in sys.argv:
        page = re.sub(r'(\| Notes \| )(\d+)', lambda m: m.group(1) + str(int(m.group(2)) + 1), page)
        page = page.replace('](AUTHORS.md)', '](NO_SUCH_FILE.md)').replace('(edge kept 2% < 40%)', '(edge kept 3% < 40%)').replace('98 of 137,648', '97 of 137,648')
        picture = {'figures/note_labels.png': (ROOT / 'figures/note_labels.png').read_bytes().replace(b'Draft ', b'Draft 9')}
    bad = check(page, picture)
    paths = {p for q in ('research_notes/note[0-9]*_*.md', 'research_notes/[0-9]*_*.md', 'notes/*[0-9]_*.md') for p in glob.glob(str(ROOT / q))}
    print(f'  for information: {sum(1 for p in paths if not AI.search(Path(p).read_text(encoding="utf-8")))} of {len(paths)} notes name no AI system')
    print(f'check_readme: {len(bad)} problem(s)' + (': ' + '; '.join(bad) if bad else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
