import numpy as np,csv
rows=list(csv.reader(open('raw.csv')))
assert len(rows)==2561
rng=np.random.default_rng(18)
for layout in ('uniform','clusters'):
 for loss in ('0','1'):
  print(layout,loss,rows[0][4:])
  x={}
  for mode in 'ABCDE':
   d=[r for r in rows if r[0]==layout and r[2:4]==[loss,mode]]
   assert len(d)==128 and len({r[1] for r in d})==128
   x[mode]=a=np.array([r[4:] for r in d],float)
   print(mode,a.mean(0).round(2),'retention %',round(100*a[:,7].sum()/a[:,6].sum(),2))
  for i,j,k in [('E','D',0),('E','D',5),('D','A',2),('D','A',0),('E','A',0)]:
   v=x[i][:,k]-x[j][:,k]
   print(i+'-'+j,rows[0][4+k],round(v.mean(),3),np.percentile(rng.choice(v,(10000,len(v))).mean(1),[2.5,97.5]).round(3))
