"""B. Synthetic, integer years only. No data interface."""
from fractions import Fraction as Q
from itertools import product

def need(ok):
    if not ok:
        raise AssertionError

def bounds(t,a,b,delay):
    lo,hi=delay
    s=t-lo
    upper = 1-b if s<4 else 1-a if s<11 else Q(1)
    lower = Q(0) if hi is None or t<30+hi else a if t<38+hi else b
    return lower,upper

def check():
    regimes={'same':(0,0),'fixed8':(8,8),'cap8':(0,8),'open':(0,None)}
    years=sorted({u+i for u in (4,11,30,38,12,19,38,46) for i in (-1,0,1)}
                 |{-10000,10000,20000})
    # Enumerate extremal distributions independently: all mass in each
    # stratum at a single available support point and deterministic delay.
    groups={i:[] for i in range(3)}
    for x in [-100000,*range(-10,66),100000]:
        groups[int(4<=x<=38)+int(11<=x<=30)].append(x)
    for a,b in [(Q(68,100),Q(95,100)),(Q(675,1000),Q(945,1000)),
                (Q(684999,1000000),Q(954999,1000000))]:
        for name,delay in regimes.items():
            l,r=delay
            d=[l,r if r is not None else 200000]
            masses=[1-b,b-a,a]
            supports=[{t+z for t in g for z in d} for g in groups.values()]
            for year in years:
                states=[{p*int(u<=year) for u in support} for p,support in zip(masses,supports)]
                cdfs=[sum(v) for v in product(*states)]
                need((min(cdfs),max(cdfs))==bounds(year,a,b,delay))
    print('year',*regimes,sep='\t')
    for t in years:
        print(t,*['..'.join(str(int(100*p)) for p in bounds(t,Q(68,100),Q(95,100),d))
                  for d in regimes.values()],sep='\t')

if __name__=='__main__':
    check()
