"""Classes without syntax. Frozen in PLAN.md before the E2424 forecast."""
import sys,itertools,random,json
from pathlib import Path
from math import log2,comb,sqrt,fsum
from fractions import Fraction as F
from statistics import fmean,median
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ending_laws as m,ending_eval as ev
from ending_check import close,oracle
OUT=Path(__file__).resolve().parents[1]/'reports/ending_transfer'

def overlap(M,s,k):
    return 1-F(comb(M-s,k),comb(M,k)-comb(s,k))
def test_small():
    # Directly enumerate conditional overlap, depletion, expected mass on an unseen ending.
    for M in range(3,10):
        for s in range(1,M):
            S=set(range(s))
            for k in range(1,M+1):
                chosen=list(itertools.combinations(range(M),k))
                values=[sorted(set(t)-S) for t in chosen]
                assert F(sum(map(len,values)),len(values))==F(k*(M-s),M)
                ok=[a for a in values if a]
                assert F(sum(len(a)<k for a in ok),len(ok))==overlap(M,s,k)
                for j in range(s,M):
                    assert sum(F(j in a,len(a)) for a in ok)/len(ok)==F(1,M-s)
    assert [overlap(6,2,k) for k in range(1,6)]==[0,F(4,7),F(4,5),F(14,15),1]
    # Two donors, one from each class. Query has one known of three class endings.
    # Enumerate independent held suffix and all donor inventories, checking the
    # equal and doubled votes with explicit rational marginals.
    for same in (True,False):
        stock=list(range(6))
        a,b=(stock[:3],stock[3:]) if same else (stock,stock)
        outcomes=[]
        for e,L,R in itertools.product(a[1:],itertools.combinations(a,2),itertools.combinations(b,2)):
            X,Y=set(L)-{0},set(R)-{0}
            l,r=F(e in X,len(X)),F(e in Y,len(Y))
            s,t=1+int(0 in L),1+int(0 in R)
            outcomes.append(((l+r)/2,(s*l+t*r)/(s+t)))
        u,w=[sum(z)/len(z) for z in zip(*outcomes)]
        assert (u,w)==((F(1,4),F(11,36)) if same else (F(1,5),F(1,5)))
    # Verify coefficient, TV supremum and likelihood ratio bounds by finite rational grid.
    for n in range(2,32):
        for k in range(1,n):
            f=F(k,n)
            coeff=f*(1-f)/(2*(1+f))
            assert float(coeff)<(3-2*sqrt(2))/2
            for B,C,H in itertools.product([F(i,3) for i in range(4)],repeat=3):
                P=(H+f*B+(1-f)*C)/2
                Q=(H+(2*f*B+(1-f)*C)/(1+f))/2
                assert Q-P==coeff*(B-C)
                if P:assert 1/(1+f)<=Q/P<=2/(1+f)
    p=(F(1,3)+F(2,5))/2
    q=(F(1,3)+F(4,7))/2
    assert q-p==F(3,35) and q/p==F(95,77)
    f=sqrt(2)-1
    for n in [10,100,1000,10000]:
        v=round(n*f)/n
        assert abs((3-2*sqrt(2))/2-v*(1-v)/(2*(1+v)))<1/n**2
    print('PASS exact conditional inventories, rational two-donor marginals, likelihood and TV grid')

def run(law,j):
    rng=random.Random(f'ends/classes/{law}/{j}')
    bases=['a'+z+'abc' for z in m.ENDS[:40]]
    assert len(set(bases))==40 and len({tuple(m.contexts(t)) for t in bases})==1
    fit=[]
    held=[]
    for i,x in enumerate(bases):
        c=i%2
        options=m.ENDS[10*c:10*(c+1)] if law=='class' else m.ENDS[:20]
        k=2+(i//2)%3
        T=rng.sample(options,k+1)
        fit.extend(x+y for y in T[:-1])
        held.append(x+T[-1])
    assert not set(fit)&set(held)
    book=m.learn(fit)
    check=oracle(fit)
    inventory=[]
    for i,x in enumerate(bases):
        d=m.forecast(book,x)
        check(x,d)
        d['shuffle']=m.controls(d,f'CLASS/{law}/{j}/{i}')
        inventory.append(d)
    offered=overlap_n=empty=tokens=remaining=0
    rows=[]
    for i,(d,y) in enumerate(zip(inventory,held)):
        e=m.IX[y[-2:]]
        assert e not in d['S']
        diff,_=ev.alternatives(d)
        offered+=e in diff
        overlap_n+=d['b'].bit_count()
        empty+=d['empty']
        tokens+=len(fit)-len(d['S'])
        remaining+=sum(len(a) for k,a in d['D'])
        rows.append([log2(d['q'][e]/d['p'][e]),log2(d['q'][e]/d['F'][e])]+diff.get(e,[0.]*198))
    v=list(map(fmean,zip(*rows)))
    return dict(qp=v[0],qF=v[1],wins=[sum(z>1e-12 for z in v[i:i+99]) for i in (2,101)],
                edges=40*39,empty=empty,overlap=overlap_n,before=tokens,after=remaining,
                offered=offered,marginT=fmean(v[2:101]),marginA=fmean(v[101:]))

def report(data):
    for law,cases in data.items():
        print(law,len(cases))
        for k in ['qp','qF','marginT','marginA','empty','overlap','before','after','offered']:
            y=[v[k] for v in cases]
            print(k,fmean(y),min(y),max(y),sum(x>0 for x in y))
        for h in [0,1]:
            y=[t['wins'][h] for t in cases]
            print('wins',min(y),median(y),max(y),sum(v>=95 for v in y))
        print('both',sum(min(v['wins'])>=95 for v in cases))
if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['test'],['run'],['read'])
    if sys.argv[1]!='read':test_small()
    if sys.argv[1]=='run':
        for law in ('class','uniform'):
            for j in range(20):
                record=run(law,j)
                with (OUT/f'{law}_{j:02d}.json').open('x',newline='\n') as f:
                    print(json.dumps(record,sort_keys=True),file=f)
                if j%5==4:print(law,j+1,flush=True)
    if sys.argv[1]!='test':
        report({k:[json.loads((OUT/f'{k}_{i:02d}.json').read_bytes()) for i in range(20)] for k in ['class','uniform']})
