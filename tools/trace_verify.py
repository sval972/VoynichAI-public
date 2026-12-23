"""Independent readback of all sufficient entries, with no package or intake imports."""
from collections import Counter,defaultdict
from fractions import Fraction
from random import Random

def check(v):
    if not v:raise ValueError('audit mismatch')

def verify(rows,out,inventory):
    A={}
    for r in rows:
        key=r['line'],r['offset']
        check(key not in A and r['reason']=='usable' and r['kept'] in (0,1))
        l,r0,L,R=r['ends']
        check(min(l,L)>0 and min(r0,R)>=0 and all(type(x)==int for x in r['ends']))
        check(r['cls'] in ('within','between') and r['pic'] and len(r['trust'])==2)
        A[key]=(r0-l,(R-L)*int(r['cls']=='between'))
    check([sum(z['kept']==v for z in rows) for v in (0,1)]==
          [inventory['reasons']['usable'].get(k,0) for k in ('omitted','kept')])
    g=defaultdict(Counter)
    def inc(key,h,x,y):
        g[key][h,0]+=1
        for i in (0,1):
            g[key][h,i+1]+=int(x[i]>y[i])-int(x[i]<y[i])
            g[key][h,i+3]+=int(x[i]==y[i])
    for p in rows:
        if p['kept']!=1:continue
        for q in rows:
            if q['kept'] or q['line']==p['line']:continue
            if any(p[k]!=q[k] for k in ('face','cls','pic')):continue
            check(p['sheet']==q['sheet'] and p['split']==q['split'])
            a=A[p['line'],p['offset']]
            b=A[q['line'],q['offset']]
            for key in ('all','class/'+p['cls'],'split/'+p['split'],'trust/'+'/'.join(list(p['trust'])+list(q['trust']))):
                inc(key,p['sheet'],a,b)
    def one(c,h):
        x,y=(Fraction(c[h,0]+c[h,i],c[h,0]*2) for i in [1,2])
        return x,y,x-y
    def mean(c,S):
        return [sum(col)/len(S) for col in zip(*(one(c,h) for h in S))]
    def summary(c,S):
        return {'sheets':len(S),'pairs':sum(c[h,0] for h in S),'credits':list(map(float,mean(c,S))),
                'ties':[sum(c[h,i] for h in S) for i in [3,4]]}
    check(set(out['stats'])==set(g))
    for key,c in g.items():
        H=sorted({h for h,i in c})
        s=summary(c,H)
        check(s==out['stats'][key])
        if key!='all':
            t,k=key.split('/',1)
            check(s['pairs']==inventory['strata'][t][k])
    c=g['all']
    H=sorted({h for h,i in c})
    check(out['stats']['all']['pairs']==inventory['comparisons']['eligible'])
    check(set(H)=={h for h,v in inventory['by_sheet'].items() if v.get('eligible')})
    check(out['by_sheet']=={h:summary(c,[h]) for h in H})
    check(all(c[h,0]==inventory['by_sheet'][h]['eligible'] for h in H))
    drops={h:mean(c,H[:i]+H[i+1:]) for i,h in enumerate(H)}
    check(out['omissions']=={k:list(map(float,v)) for k,v in drops.items()})
    x,y,d=mean(c,H)
    flags=[20*x>=13,20*d>=1,all(2*r[0]>1 for r in drops.values()),all(r[0]>r[1] for r in drops.values())]
    check(flags==out['gates'] and out['passed']==all(flags))
    gen=Random(24172026)
    draws=[mean(c,[gen.choice(H) for _ in H]) for _ in range(2000)]
    check(out['ranges']==[[float(sorted(z)[i]) for i in (50,1949)] for z in zip(*draws)])
    return dict(pairs=out['stats']['all']['pairs'],sheets=len(H),criteria=flags,passed=all(flags))
