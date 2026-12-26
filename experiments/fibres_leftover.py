"""Control for round 7: with every fibre removed, does the taught order still appear from rhythm left over from teaching?
   python experiments/fibres_leftover.py   (about 20 seconds). Prints only; numbers are copied into docs/ROUND7.md."""
import sys,copy;sys.path.insert(0,__import__('os').path.dirname(__file__));import fibres as F,numpy as np
from multiprocessing import Pool
def one(a):
    seed,gap,fresh=a
    net=F.teach(seed,gap,1.0,5)
    if fresh:
        n2=F.Net(seed+500);n2.c,n2.delay=net.c.copy(),net.delay.copy();net=n2
    net.c=np.zeros_like(net.c)                    # no fibres at all: only the units' own rhythm
    for _ in range(600): net.step(trigger=True)
    ok=0;hops=[]
    for _ in range(F.TRIALS):
        for _ in range(173): net.step(trigger=True)
        z=copy.deepcopy(net);first=[None]*4
        for k in range(3*gap+25):
            on=z.step(trigger=True)
            for u in range(4):
                if on[u] and first[u] is None: first[u]=k
        g,h=F.score(first,0);ok+=g;hops+=h
    return ok/F.TRIALS,hops
if __name__=='__main__':
    with Pool(8) as p:
        for gap in (8,16):
            for fresh in (False,True):
                R=p.map(one,[(s,gap,fresh) for s in range(8)])
                h=[v for r in R for v in r[1]]
                print('gap',gap,'fresh' if fresh else 'continuous','order 0123 without fibres:',np.mean([r[0] for r in R]).round(3),'median hop',np.median(h) if h else None,'n',len(h))
