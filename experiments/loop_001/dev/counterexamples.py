"""LOOP-001 development only. Synthetic arithmetic, no files, network or benchmark data.
ChatGPT (OpenAI GPT-6), direction only by Chad Holland. Independent review pending.
This deliberately small oracle is separate from the future study scorer.
"""
import math
from random import Random
from statistics import mean

def check(cond, message):
    if not cond:
        raise ValueError(message)

def letter_view(values):
    check(len(values)==5 and all(math.isfinite(x) and x>=0 for x in values), "bad distribution")
    check(math.isclose(sum(values),1,abs_tol=1e-12,rel_tol=0), "invalid sum")
    mass = sum(values[:4])
    check(mass>0, "no mass")
    best = max(values[:4])
    return "ABCD"[values[:4].index(best)], best/mass, mass

def wrong_delta(pairs):
    # Tuples (gold, answer 1, answer 4, score 1 in points, score 4 in points).
    wrong = [row for row in pairs if row[1]!=row[0] and row[2]!=row[0]]
    if len(wrong)<40:
        return None
    return mean(h-l for _,_,_,l,h in wrong),sum(a!=b for _,a,b,_,_ in wrong)

def toy_interval(deltas):
    # Explicit, fixed recipe for this example ONLY. It has no role in the real run.
    r=Random(6401)
    n=len(deltas)
    vals=sorted(sum(r.choices(deltas,k=n))/n for _ in range(10000))
    return vals[249],vals[9749]

def main():
    print("LOOP-001 | MADE-UP EXAMPLES ONLY | no model, dataset or study results")
    demos = [letter_view([.891,.033,.033,.033,.01]),letter_view([.0009,.00004,.00003,.00003,.999])]
    check(all(a=="A" and math.isclose(c,.9) for a,c,m in demos),"conditional")
    print("1. Both winners show 90% among A-D. Total mass on those letters is " +
          " versus ".join(f"{m:.1%}" for _,_,m in demos)+".")
    rows=[("A","B","C",90,50)]*40+[("A","A","D",75,98),("A","B","A",80,90)]
    check(wrong_delta(rows)==(-40,40),"changed letter or mask")
    print("2. All 40 paired mistakes change from B to C. P3 still measures -40 points.")
    check(wrong_delta(rows[1:]) is None,"39 is too few")
    print("3. With 39 paired mistakes P3 stays undecided. Crossovers do not count.")
    check(wrong_delta([(g,b,a,h,l) for g,a,b,l,h in rows])==(40,40),"swap")
    check(wrong_delta([(g,a,b,l,l) for g,a,b,l,h in rows])==(0,40),"null")
    print("4. Swapping endpoints reverses the sign. Identical scores give exactly zero.")
    a1,a2,a3,a4=50,64,61,70
    check((a2-a1)-((a3-a2)+(a4-a3))==2*a2-a1-a4==8,"second increment")
    print("5. With accuracies 50, 64, 61, 70 percent, P2 is +8 points.")
    check(not (-3 < -3 and 1 < 3) and not (-3 < -1 and 3 < 3),"strict equivalence")
    print("6. Strict P4 rejects either interval endpoint touching -3 or +3 points.")
    overall=abs(mean([60,60,90,90])-mean([100,100,100,0]))
    grouped=mean([abs(60-100),abs(90-50)])
    check((overall,grouped)==(0,40),"calibration gap")
    print("7. Overall gap is 0 points while the two equally sized groups each miss by 40.")
    key=[0]*100+[1]*60+[2]*20+[3]*20
    preds=[0]*200
    Random(11).shuffle(key)
    hits=[sum(int((g+k)%4==p) for g,p in zip(key,preds)) for k in range(4)]
    check(hits[0]==100 and sum(hits)==len(key),"key balance")
    print("8. All-A guesses on a skewed key still score 50% after shuffling. Four cyclic keys average 25%.")
    # Picked deliberately by searching artificial shuffle seeds for an example.
    # This establishes possibility only. It is not a false-positive rate estimate.
    r=Random(179)
    shuffled=[r.sample([90,80,70,60],4) for _ in range(40)]
    d=[s[3]-s[0] for s in shuffled]
    lo,hi=toy_interval(d)
    check(hi<0, "expected counterexample missing")
    print(f"9. One selected shuffle leaves a mean of {mean(d):+.2f} points, 95% toy interval [{lo:+.3f}, {hi:+.3f}].")
    print("   This is a chosen counterexample. It gives no estimate of how often this happens.")
    for bad in ([.1]*4,[.25,.25,float('nan'),.25,.25],[0,0,0,0,1],[.9,.1,.1,0,0],[-.1,.1,.3,.6,.1]):
        try:
            letter_view(bad)
        except ValueError:
            continue
        raise RuntimeError("malformed case accepted")
    print("10. Five malformed probability fixtures rejected.")
if __name__=="__main__":
    main()
