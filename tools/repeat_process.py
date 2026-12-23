"""Wholly invented process diagnostic. No intake."""
from pathlib import Path
import sys,math,json,random
from collections import Counter
from fractions import Fraction as F
from itertools import permutations,product
from statistics import fmean,pstdev
sys.path.insert(0,str(Path(__file__).resolve().parent))
import repeat_measure as m
from repeat_admit import OUT
def stocks(n,width):
    return [tuple(x*width for x in (a,a,b)) for a,b in [('a','b'),('c','d'),('e','f')][:n]]
def joined(cells):return sum(cells,())
def block(z):return [z[i:i+3] for i in range(0,len(z),3)]
def orders(c,arm):
    if arm==0:
        for p in permutations(joined(c)):yield block(p)
    else:
        assign=[list(permutations(s)) if arm==1 else [s,s[::-1]] for s in c]
        yield from product(*assign)
def values(x,y):
    # Interior triple at each of two different widths per row.
    A=sum(int(u==v) for r in (x,y) for u,v in zip(r,r[1:]))
    pairs=lambda r:sum(v*(v-1)//2 for v in Counter(r).values())
    L=F(2,3)*(pairs(x)+pairs(y))
    P=F(4,15)*pairs(x+y)
    return A,L,P,A-L,L-P,A-P
def exact(arm):
    dist=[]
    for size in (1,2):
        freq=Counter()
        for x,y in orders(stocks(2,size),arm):
            z=values(x,y)
            assert m.score(m.line(('',*x,'')),m.line(('',*y,'')))==list(z[3:]+z[:3])
            freq[z]+=1
        dist.append(freq)
    together=Counter()
    for (x,i),(y,j) in product(*(v.items() for v in dist)):
        together[tuple(a+b for a,b in zip(x,y))]+=i*j
    n=sum(together.values())
    mu=[sum(v[k]*j for v,j in together.items())/F(n) for k in range(6)]
    assert mu[5]==mu[3]+mu[4]
    return dict(n=n,mean=list(map(str,mu)),outcomes=[[list(map(str,v)),j] for v,j in sorted(together.items())])
def sampled(c,arm,rng):
    if arm==0:return block(tuple(rng.sample(joined(c),k=3*len(c))))
    if arm==1:return [tuple(rng.sample(t,k=3)) for t in c]
    return [t if rng.randrange(2) else t[::-1] for t in c]
def sim(arm):
    rng=random.Random(2026122101+arm)
    runs=[]
    for _ in range(4000):
        a,b=[sampled(stocks(3,w),arm,rng) for w in (1,2)]
        links=[]
        for j in (0,1):
            v=tuple(x+y for x,y in zip(values(a[j],a[j+1]),values(b[j],b[j+1])))
            links.append(tuple(map(float,v)))
        runs.append(links)
    info={}
    for k,name in enumerate(('A','L','P','order','allocation','total')):
        a,b=([r[i][k] for r in runs] for i in (0,1))
        obs=[(u+v)/2 for u,v in zip(a,b)]
        cov=fmean((u-fmean_a)*(v-fmean_b) for fmean_a,fmean_b in [(fmean(a),fmean(b))] for u,v in zip(a,b))
        uncorr=math.hypot(pstdev(a),pstdev(b))/2
        assert abs(pstdev(obs)**2-uncorr**2-cov/2)<1e-10
        info[name]=[fmean(obs),pstdev(obs),cov,uncorr]
    return info
def main():
    out={}
    for i,k in enumerate(('uniform','concentrate','juxtapose')):
        out[k]=dict(exact=exact(i),three_lines=sim(i))
        print(k,out[k]['exact']['n'],out[k]['exact']['mean'],out[k]['three_lines'])
    # A static field template placing a category twice and a distinct terminator
    # has exactly the same visible outcome as copying the first slot locally.
    fixed=[('edge',*x,*y,'edge') for x,y in zip(stocks(2,1),stocks(2,2))]
    copy=[(r[0],r[1],r[1],r[3],r[4],r[4],r[6],r[7]) for r in fixed]
    assert fixed==copy
    def result(lines):return [str(v) for v in m.score(*map(m.line,lines))]
    out['template']=result(fixed)
    error=[('edge','aa','b','aa','aa','bb','edge'),fixed[1]]
    assert ''.join(error[0])==''.join(fixed[0])
    out['merged']=result(error)
    print('template/merged',out['template'],out['merged'])
    path=OUT/'process.json'
    buf=json.dumps(out,sort_keys=True,indent=1).encode()+b'\n'
    if path.exists():assert path.read_bytes()==buf
    else:
        with path.open('xb') as f:f.write(buf)
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.flags.no_site
    main()
