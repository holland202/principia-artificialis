#!/usr/bin/env python3
"""check_readme.py - do the numbers and links on the front page still agree with the files they come from?

  python scripts/check_readme.py              exit 0 if they agree, exit 1 if not
  python scripts/check_readme.py --sabotage   makes one number, one link and the pasted output wrong in a copy. Must exit 1

Sources: NOTES_INDEX.md, results/NUMBER_CHECK.md and results/reference_outputs/note047.txt. Both tables go stale on their own, so run
make_index.py and check_numbers.py first if notes have changed. This opens no web page, runs no experiment and judges no sentence.
Standard library only.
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
    label = [rows.get(p.split('/')[-1]) for p, t in tier.items() if t == 'Verified']
    return {'notes': len(tier), 'verified': count['Verified'], 'drafts': count['Draft'], 'speculative': count['Speculative'], 'no tier': count['Unmapped'],
            'notes in the number check': len(rows), 'found': found, 'measured': total, 'not found': total - found,
            'not found in Verified notes': sum(r[2] for r in label if r), 'Verified, some missing': sum(1 for r in label if r and r[2]),
            'Verified, not comparable': sum(1 for r in label if not r or r[0] == 0), 'Verified, complete': sum(1 for r in label if r and r[0] and not r[2])}


ON_PAGE = ((r'\| Notes \| (\d+),', ('notes',)),
           (r'\| Labelled "Verified"[^|]*\| (\d+) \|', ('verified',)),
           (r'\| Drafts \| (\d+) \|', ('drafts',)),
           (r'\| Speculative[^|]*\| (\d+) \|', ('speculative',)),
           (r'\| No tier yet \| (\d+) \|', ('no tier',)),
           (r'in the (\d+) notes where this can be compared \| (\d+) of (\d+)\. The other (\d+) are listed', ('notes in the number check', 'found', 'measured', 'not found')),
           (r'(\d+) of the (\d+) numbers stand in notes labelled "Verified"', ('not found in Verified notes', 'not found')),
           (r"Of these (\d+) notes, (\d+) have at least one number that isn't found, (\d+) could not be compared and (\d+) is complete",
            ('verified', 'Verified, some missing', 'Verified, not comparable', 'Verified, complete')))


def slug(heading):
    return re.sub(r'[^\w\- ]', '', re.sub(r'[*`]', '', heading).strip().lower()).replace(' ', '-')


def check(page):
    have, bad = facts(), []
    for pattern, names in ON_PAGE:
        m = re.search(pattern, page)
        for k, name in enumerate(names):
            says = int(m.group(k + 1)) if m else None
            right = says == have[name]
            print(f'  {"ok       " if right else "DIFFERENT"} {name}: the page says {says if m else "nothing (the sentence is gone)"}, the files say {have[name]}')
            if not right:
                bad.append(name)
    links = re.findall(r'\]\(([^)\s]+)\)', page) + re.findall(r'(?:src|srcset|href)="([^"]+)"', page)
    local = sorted({x for x in links if not re.match(r'[a-z]+:', x)})
    for x in local:
        path, _, anchor = x.partition('#')
        target = ROOT / path
        if not target.exists():
            bad.append(x)
            print(f'  BROKEN    {x}: no such file')
        elif anchor and anchor not in {slug(h) for h in re.findall(r'(?m)^#+\s+(.*?)\s*$', target.read_text(encoding='utf-8'))}:
            bad.append(x)
            print(f'  BROKEN    {x}: no such heading')
    print(f'  {len(local)} links inside the repository looked at; links to web pages are not opened')
    pasted = read('results/reference_outputs/note047.txt').strip() in page
    print(f'  {"ok       " if pasted else "DIFFERENT"} the pasted output is the recorded output of note047_reference.py')
    return bad + ([] if pasted else ['pasted output'])


def main():
    page = read('README.md')
    if '--sabotage' in sys.argv:
        page = re.sub(r'(\| Notes \| )(\d+)', lambda m: m.group(1) + str(int(m.group(2)) + 1), page)
        page = page.replace('](AUTHORS.md)', '](NO_SUCH_FILE.md)').replace('16/16 (perfect code)', '15/16 (perfect code)')
    bad = check(page)
    paths = {p for q in ('research_notes/note[0-9]*_*.md', 'research_notes/[0-9]*_*.md', 'notes/*[0-9]_*.md') for p in glob.glob(str(ROOT / q))}
    print(f'  for information: {sum(1 for p in paths if not AI.search(Path(p).read_text(encoding="utf-8")))} of {len(paths)} notes name no AI system')
    print(f'check_readme: {len(bad)} problem(s)' + (': ' + '; '.join(bad) if bad else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
