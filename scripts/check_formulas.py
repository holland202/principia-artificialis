#!/usr/bin/env python3
"""Find documents whose formulas or code boxes are damaged, in the ways that happened in this repository.

    python scripts/check_formulas.py              all tracked .md files, exit 1 if something is damaged
    python scripts/check_formulas.py FILE ...     only these
    python scripts/check_formulas.py --sabotage   plant each fault once; exit 1 when all are found, 2 when one is missed

Looks for: code boxes that never close, control characters, LaTeX words without their backslash in running text,
formulas marked with \\( \\) or \\[ \\] (GitHub shows those as plain text), and "[" alone on a line where a formula
began. It does not check that a formula is right. Standard library only.
"""
import re
import subprocess
import sys

WORDS = ('mathcal|mathbb|mathbf|mathrm|gamma|kappa|lambda|alpha|theta|Theta|Gamma|Phi|psi|Psi|ell|nabla|partial|'
         'frac|sqrt|sum|int|cdot|cdots|dots|langle|rangle|infty|mapsto|approx|propto|operatorname')
BARE = re.compile(r'(?<![\\A-Za-z0-9_./`-])(' + WORDS + r')(?=[_^{\[]|\s*\\[a-z])')


def problems(text):
    out = []
    fences = [i for i, l in enumerate(text.split('\n'), 1) if re.match(r'\s*```', l)]
    if len(fences) % 2:
        out.append((fences[-1], 'code box opened or closed once too often'))
    for m in re.finditer(r'[\x00-\x08\x0b\x0c\x0e-\x1f]|\r(?!\n)|\t(?=heta|ext\{|imes|au\b|ilde|o\b)', text):
        out.append((text.count('\n', 0, m.start()) + 1, 'control character %r' % m.group(0)))
    prose = re.sub(r'(?ms)^[ \t]*```.*?^[ \t]*```', lambda m: '\n' * m.group(0).count('\n'), text)
    prose = re.sub(r'`[^`\n]*`', '', prose)
    prose = re.sub(r'(?m)^( {4}|\t).*$', '', prose)
    for pat, say in ((BARE, 'LaTeX word without its backslash'), (re.compile(r'(?<!\\)\\[(\[]'), 'formula marked with \\( or \\['),
                     (re.compile(r'(?m)^\s*\[\s*$'), 'a lone "["')):
        out += [(prose.count('\n', 0, m.start()) + 1, f'{say}: {m.group(0).strip()}') for m in pat.finditer(prose)]
    return sorted(out)


FAULTS = ['```python\nprint(1)\n', 'a \x0crac{1}{2}', 'x \times y', 'let (mathcal{T}) be', r'the state \(x\)', '[\nx = 1\n]\n', 'a \rho']


def main(argv):
    if '--sabotage' in argv:
        missed = [f for f in FAULTS if not problems(f)]
        clean = problems('Let $\\mathcal{T}$ be, in `(mathcal{T})`, [a](b).\n\n```\n[\n```\n')
        print(f'{len(FAULTS) - len(missed)} of {len(FAULTS)} planted faults found, clean text flagged {len(clean)} times')
        return 2 if missed or clean else 1
    files = argv or [f for f in subprocess.run(['git', 'ls-files', '-z', '*.md'], capture_output=True, text=True, check=True).stdout.split('\0') if f]
    n = 0
    for f in files:
        with open(f, encoding='utf-8', newline='') as h:
            for line, what in problems(h.read()):
                n += 1; print(f'{f}:{line}: {what}')
    print(f'{len(files)} documents, {n} damaged places')
    return 1 if n else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
