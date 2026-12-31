"""What if a planted fault is not planted, or nobody notices it? Every workflow step that uses --sabotage must then fail.
Each --sabotage command in turn loses the flag, so it does its ordinary run; the other commands stay as they are.
Usage: python ignored.py CLONE [SECONDS]        needs PyYAML, numpy, scipy, matplotlib; each case runs in its own copy."""
import glob, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import yaml
tree, limit = os.path.abspath(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 150
only = sys.argv[3:]  # with names given: these scripts alone, and the whole step, preparation included
SHIM = '''#!/bin/bash
hit=0; for a in "$@"; do case "$a" in *SCRIPT) hit=1;; esac; done
args=(); for a in "$@"; do if [ "$a" = --sabotage ] && [ $hit = 1 ]; then echo x >> COUNT; else args+=("$a"); fi; done
exec REAL "${args[@]}"
'''
cases = []
for f in sorted(glob.glob(tree + '/.github/workflows/*.yml')):
    for j in yaml.safe_load(open(f))['jobs'].values():
        for s in j.get('steps', []):
            run = s.get('run', '')
            for name in dict.fromkeys(re.findall(r'(?:python3?|node)\s+(\S+\.(?:py|js))[^\n;|&]*--sabotage', run)): cases.append((os.path.basename(f), s, name)) if not only or any(o in f + name for o in only) else None
def one(case):
    file, step, name = case; tmp = tempfile.mkdtemp(); subprocess.run(['git', 'clone', '-q', '--shared', tree, tmp + '/t'], check=True, stderr=subprocess.DEVNULL); os.mkdir(tmp + '/bin')
    for cmd, real in (('python', sys.executable), ('python3', sys.executable), ('node', shutil.which('node') or '/bin/false')):
        open(f'{tmp}/bin/{cmd}', 'w').write(SHIM.replace('REAL', real).replace('SCRIPT', os.path.basename(name).strip('"').replace('$x', '*')).replace('COUNT', tmp + '/count')); os.chmod(f'{tmp}/bin/{cmd}', 0o755)
    lines = [l for l in step['run'].splitlines() if only or '--sabotage' in l or not l.strip().startswith('python')]
    open(tmp + '/step.sh', 'w').write('\n'.join(lines)); shell = ['bash', '--noprofile', '--norc', '-eo', 'pipefail'] if step.get('shell') == 'bash' else ['bash', '-e']
    env = dict(os.environ, RUNNER_TEMP=tmp, PATH=tmp + '/bin:' + os.environ['PATH'], PYTHONDONTWRITEBYTECODE='1', OPENBLAS_NUM_THREADS='1'); start = time.time()
    try: r = subprocess.run(shell + [tmp + '/step.sh'], cwd=os.path.join(tmp, 't', step.get('working-directory', '')), env=env, capture_output=True, text=True, errors='replace', timeout=limit); code, tail = r.returncode, ' / '.join((r.stdout + r.stderr).splitlines()[-2:])
    except subprocess.TimeoutExpired: code, tail = 'TIMEOUT', ''
    stripped = os.path.exists(tmp + '/count'); shutil.rmtree(tmp, ignore_errors=True)
    word = 'NOT REACHED' if not stripped and code != 'TIMEOUT' else 'UNKNOWN' if code == 'TIMEOUT' else 'ACCEPTED' if code == 0 else 'refused'
    return word, '%-11s exit %-7s %5.1fs %s: %s%s' % (word, code, time.time() - start, file, name, '' if word == 'refused' else '  | ' + tail[:200])
with ThreadPoolExecutor(4) as pool: out = list(pool.map(one, cases))
print('\n'.join(l for _, l in out)); print({w: sum(x == w for x, _ in out) for w in ('refused', 'ACCEPTED', 'NOT REACHED', 'UNKNOWN')})
