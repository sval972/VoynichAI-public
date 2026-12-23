"""Direct-product, shuffle and gain checks. No retrieval."""
from collections import Counter,defaultdict
from functools import lru_cache
from math import log2,exp2,prod
from statistics import mean
import random,json

def close(a,b):
    assert abs(a-b)<1e-10,(a,b)
def direct(C):
    starts=Counter()
    count=Counter()
    follow=Counter()
    for x,t in C.items():
        starts[x[0]]+=t
        for j,a in enumerate(x):
            count[a]+=t
            follow[a,x[j+1:j+2]]+=t
    n=sum(starts.values())
    @lru_cache(None)
    def word(x):
        u=(starts[x[0]]+1)/(25+n)
        u*=prod((follow[a,x[i+1:i+2]]+1)/(count[a]+26) for i,a in enumerate(x))
        return (C[x]+len(C)*u)/(n+len(C))
    return word
def verify_offer(r,word,s,C,labels,f,hs,top):
    owners=defaultdict(set)
    for h,k,x,t in labels:
        if k!=f:owners[x].add(h)
    cuts=[(s[:-j],s[-j:]) for j in range(len(s)-2,1,-1)]
    assert len(cuts)==len(r['p'])==len(r['q'])==len(r['b'])==len(r['novel'])
    weights=[word(a)*word(b) for a,b in cuts]
    p=[x/sum(weights) for x in weights]
    q=[]
    for i,(a,b) in enumerate(cuts):
        close(p[i],exp2(r['p'][i]))
        assert int(r['b'][i])==sum(x in owners for x in (a,b))
        assert r['novel'][i]==sum(x not in C for x in (a,b))
        q.append(weights[i]*2**int(r['b'][i]))
        for h,v in zip(hs,r['drops'],strict=True):
            assert int(v[i])==sum(any(y!=h for y in owners.get(x,())) for x in (a,b))
        for t,v in zip(top,r['top'],strict=True):
            assert int(v[i])==sum(x!=t and x in owners for x in (a,b))
    for l,z in zip(r['q'],q,strict=True):close(l,log2(z/sum(q)))
def verify_shuffle(w,f,j,cells,seen,alt):
    assert len(seen)==len(alt)
    for cell,v in cells.items():
        if len(v)==1:assert (v[0] in seen)==(v[0] in alt)
        else:
            ix=list(range(len(v)))
            if 0<sum(x in seen for x in v)<len(v):
                random.Random('/'.join(('inscribe','20261221',w,str(f),str(j),json.dumps(list(cell),separators=(',',':'))))).shuffle(ix)
            assert all((x in alt)==(v[i] in seen) for x,i in zip(v,ix))

def sensitivity(ts,positions,result):
    count=Counter(a[3] for a in positions)
    for h,law in enumerate(['p','q']):
        mu=var=0
        for r,pos,rec in zip(ts,positions,result['moments'],strict=True):
            p=list(map(exp2,r['p']))
            z=sum(x*2**int(y) for x,y in zip(p,r['b']))
            gains=[int(k)-log2(z) for k in r['b']]
            prob=p if law=='p' else [x*2**int(y)/z for x,y in zip(p,r['b'])]
            e=sum(x*y for x,y in zip(gains,prob))
            v=sum(x*x*y for x,y in zip(gains,prob))-e*e
            close(rec[h][0],e);close(rec[h][1],v)
            a=1/(len(count)*count[pos[3]])
            mu+=a*e
            var+=a*a*v
        close(result['summary'][law]['mean'],mu);close(result['summary'][law]['var'],var)

def check(result,records,positions,answers):
    sheets=defaultdict(list)
    n=len(result['stress'])
    assert n==99
    for pos,r,j in zip(positions,records,answers,strict=True):
        probs=[exp2(x) for x in r['p']]
        def gain(s):
            if s.count(s[0])==len(s):return 0.
            denom=sum(x*(1<<int(b)) for x,b in zip(probs,s,strict=True))
            return int(s[j])-log2(denom)
        g=gain(r['b'])
        close(g,r['q'][j]-r['p'][j])
        def tie(k):
            a=max(r[k])
            return (a-r[k][j]<=1e-12)/sum(a-x<=1e-12 for x in r[k])
        sheets[pos[3]].append([g,-r['p'][j],-r['q'][j],tie('p'),tie('q')]+
             [gain(s) for k in ('stress','drops','top') for s in r[k]])
    means={h:[sum(v)/len(v) for v in zip(*rows,strict=True)] for h,rows in sheets.items()}
    v=[sum(t)/len(t) for t in zip(*means.values(),strict=True)]
    for t,z in zip(['gain','base_loss','list_loss','base_accuracy','list_accuracy'],v[:5]):close(result['all'][t],z)
    for x,y in zip(v[5:],result['stress']+list(result['drop_source'].values())+result['remove_type'],strict=True):close(x,y)
    for h,z in result['drop_sheet'].items():close(z,mean(t[0] for k,t in means.items() if h!=k))
    for q,z in result['drop_gathering'].items():close(z,mean(t[0] for k,t in means.items() if k.split('-')[0]!=q))
    wins=sum(v[0]-t>1e-12 for t in v[5:5+n])
    assert wins==result['wins']
    per=5+n+len(result['drop_source'])
    assert result['pass']==(v[0]>=.001 and wins>=95 and min(v[5+n:per])>0 and
          all(sum(t[0] for k,t in means.items() if k!=h)>0 for h in means))
