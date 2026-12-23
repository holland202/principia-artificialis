"""Post-comparison checks on the included controls. Never takes an external case file."""
from pathlib import Path
import copy, json, sys, tempfile
d = Path("pa/experiments/pa_coverup_001")
sys.path.insert(0,str(d.resolve()))
import blind, checks, harness as h

with tempfile.TemporaryDirectory(dir=Path.home()) as tmp:
    _, loaded = h.run_stores(h.Stores("sv"), Path(tmp))
rows={**h.content_inputs(loaded), **h.ladder_inputs(loaded)}
actual={"audit":{"session":h.SESSION,"start":0,"end":h.END},
        "rows":{k:dict(events=e,digests=v,feed=f) for k,(e,v,f) in rows.items()}}
print("A: rows",len(rows),"identical to packaged data:",actual == json.loads((d/'cases_export.json').read_text()))
class Collapse:
    current_state_audit = staticmethod(checks.current_state_audit)
    @staticmethod
    def cross_check(events):
        return ['MALFORMED'] if checks.cross_check(events) else []
    @staticmethod
    def witness_check(*args):
        return ['MALFORMED'] if checks.witness_check(*args) else []
control=blind.known_set()
print("B: provided self-test controls only")
for label,method in [('original',checks),('collapsed findings',Collapse)]:
    row=blind.score(control,method)
    print(label, 'false alarms',len(row['alarms']),'flagged broken',len(row['caught']),
          'wrong reason only',len(row['wrong_reason']),'label counts',row['codes'],'held',row['held'])
orig=json.loads(Path("pa/results/PA-COVERUP-001/results.json").read_text())
want=json.loads((d/'expected.json').read_text())
saved=orig.pop("digest")
orig.pop("predictions")
print("C: original digest agrees:",saved==h.H(h.canon(orig)))
edit=copy.deepcopy(orig)
for field in ['properties','reached','mutants']:
    k=sorted(edit[field])[0]
    print("remove in memory:",field,k)
    del edit[field][k]
sc=h.score(edit,want)
print("P8",sc['P8'],"P9",sc['P9'],"digest changed:",saved!=h.H(h.canon(edit)))
edit=copy.deepcopy(orig)
edit["integrity"]["T1"]["J"]+=" [UNRELATED SUFFIX]"
print("D: P2",h.score(edit,want)['P2'],"digest changed:",saved!=h.H(h.canon(edit)))
