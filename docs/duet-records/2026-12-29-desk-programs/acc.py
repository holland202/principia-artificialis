# ChatGPT's style idea (CST-ACC-001): false alarms when drafts are treated as independent although they share a recipient or a task.
import numpy as np
from statistics import NormalDist
r=np.random.default_rng(150); Z=NormalDist()
def run(eff,sd,R,K,T=4000,base=-2.2):
    """two arms, R synthetic recipients per arm, K drafts each; a recipient shifts the log-odds of a marker by sd"""
    a=r.binomial(K,1/(1+np.exp(-(base+r.normal(0,sd,(T,R)))))); b=r.binomial(K,1/(1+np.exp(-(base+eff+r.normal(0,sd,(T,R))))))
    n=R*K; p=a.sum(1)/n; q=b.sum(1)/n; m=(p+q)/2; naive=np.abs(q-p)/np.sqrt(np.maximum(m*(1-m)*2/n,1e-12))
    A,B=a/K,b/K; t=np.abs(B.mean(1)-A.mean(1))/np.sqrt(np.maximum(A.var(1,ddof=1)/R+B.var(1,ddof=1)/R,1e-12))
    c={2:4.303,4:2.447,8:2.145,10:2.101,20:2.024,35:1.995,70:1.977,200:1.966}[R]
    return 100*(naive>1.96).mean(),100*(t>c).mean(),100*p.mean(),100*q.mean()
print("70 drafts per arm, or 200; no effect at all (false alarms, bar 5%) and an effect of about 20 points")
for sd in (0,.5,1,1.5):
    for R,K in ((2,35),(4,18),(10,7),(35,2),(70,1)) :
        x=run(0,sd,R,K); y=run(1.8,sd,R,K); print("recipient spread %.1f | %2d recipients x %2d drafts | false alarms: drafts as independent %5.1f%%, by recipient %4.1f%% | finds the effect by recipient %5.1f%% (rates %.0f%% and %.0f%%)"%(sd,R,K,x[0],x[1],y[1],y[2],y[3]))
