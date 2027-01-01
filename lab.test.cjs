// Run with node lab.test.cjs from the repository root.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const script = readFileSync('lab.html','utf8').split('<script>')[1].split('const base=')[0];
const {alarmChain,alarmExcluding,circularity,timeSuite,cloister,ledger,auc} =
  require('node:vm').runInNewContext(script+';({alarmChain,alarmExcluding,circularity,timeSuite,cloister,ledger,auc})');
assert.equal(alarmChain(10,1e6).fires,false);
assert.equal(alarmChain(11,1e6).fires,true);
assert.equal(alarmExcluding([0,0,1],2).zStar,null);
assert.equal(auc([1,1],[1,1]),0.5);
const draw=circularity();
assert.equal(draw.self,0.98771875);
assert.equal(draw.transfer,0.50690625);
assert.equal(draw.c3,true);
for(const seed of [1,23,200]) assert.equal(circularity({inflate:1,seed}).c3,null);
assert.equal(circularity({inflate:1.001}).edge,null);
const t=timeSuite();
assert.ok(t.t1 && t.t2 && t.t3);
assert.ok(t.frozen.overlap.every(x=>Math.abs(x-1)<1e-12));
assert.ok(t.two.overlap[8]<1e-12);
const q=cloister();
assert.ok(q.q0 && q.q1 && q.q2 && q.q3);
assert.equal(new Set(ledger.map(x=>x.path)).size,42);
assert.equal(ledger.filter(x=>x.num.startsWith('#041')).length,2);
console.log('Lab checks passed');
