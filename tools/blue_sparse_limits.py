"""Read only the frozen layout and already saved simulations. No fitting and no draws."""
import hashlib,sys,gzip,math,itertools
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from e2415_output_check import ROOT,PIN,view,load,need

def geometry():
    b=(ROOT/'reports/blue/denominators.json').read_bytes()
    need(hashlib.sha256(b).hexdigest()==PIN)
    t=load(b)
    # Discard original keys. Only counts and ordered cluster membership enter.
    values=[t['roster'][f'f{k}{face}'] for k in sorted(int(n) for n,v in t['decisions'].items() if v=='pair') for face in 'rv']
    need(len(values)==56 and all(a['sheet']==b['sheet'] for a,b in zip(values[::2],values[1::2])))
    return [v['sheet'] for v in values[::2]],{w:[v[w] for v in values] for w in ('IT','ZL')}

def masks(a):
    return ''.join(k if not flag else '-' for k,flag in zip('PDQ',a,strict=True))
def misses(counts,p):
    absent=[(1-p)**n for n in counts]
    # Poisson-binomial law under independent slot indicators.
    dist=[1.]
    for x in absent:
        dist=[v*(1-x)+u*x for v,u in zip(dist+[0.],[0.]+dist)]
    need(math.isclose(sum(dist),1))
    need(math.isclose(sum(k*x for k,x in enumerate(dist)),sum(absent)))
    def quantile(t):return next(k for k,v in enumerate(itertools.accumulate(dist)) if v>=t)
    return sum(absent),1-dist[0],quantile(.025),quantile(.975)

def tabulate():
    sheets,n=geometry()
    order=['---','P--','-D-','--Q','PD-','P-Q','-DQ','PDQ']
    for rate,arm in ((.01,'rare01'),(.03,'rare03'),(.34,'plant')):
        counts={w:Counter() for w in ('IT','ZL','joint')}
        for i in range(40):
            path=(ROOT/f'reports/blue/plant/{i:02}.json.gz' if arm=='plant' else ROOT/f'reports/E2415/stress/{arm}/{i:02}.gz')
            d=load(gzip.decompress(path.read_bytes()))
            need(d['arm']==arm and d.get('index',d.get('case'))==i and len(d['y'])==len(sheets))
            v=d['predictions'] if arm=='plant' else d['results']
            need(set(v)=={'IT','ZL'})
            h=[view(v[w],d['y'],sheets)[0] for w in ('IT','ZL')]
            both=[a and b for a,b in zip(*h)]
            for w,flags in zip(counts,[*h,both]):counts[w][masks(flags)]+=1
        print(arm,'patterns',order)
        for w,c in counts.items():
            need(sum(c.values())==40 and set(c)<=set(order))
            print(w,[c[k] for k in order],'fail totals',[sum(v for k,v in c.items() if f in k) for f in 'PDQ'])
            if w in n:print('absence',misses(n[w],rate))
        print('zero in both',sum((1-rate)**(a+b) for a,b in zip(n['IT'],n['ZL'])))
        print('zero in either',sum((1-rate)**a+(1-rate)**b-(1-rate)**(a+b) for a,b in zip(n['IT'],n['ZL'])))
def tests():
    for a in ((2,1),(3,2,1)):
        for p in (.01,.03,.34):
            c=Counter()
            for x in itertools.product([0,1],repeat=sum(a)):
                k=sum(sum(x[sum(a[:j]):sum(a[:j+1])])==0 for j in range(len(a)))
                c[k]+=p**sum(x)*(1-p)**(len(x)-sum(x))
            e,z,_,_=misses(a,p)
            need(math.isclose(e,sum(i*j for i,j in c.items())) and math.isclose(z,1-c[0]))
    need(masks([True,False,True])=='-D-')
if __name__=='__main__':
    tests()
    tabulate()
