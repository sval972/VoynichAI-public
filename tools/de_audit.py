"""Separate frequency, panel, reference, gate and deletion checks."""
import sys
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as X
from itertools import combinations
sys.path.insert(0,str(Path(__file__).resolve().parent))
import de_frame as f
def avg(L):return tuple(sum(v)/len(v) for v in zip(*L,strict=True))
def weights(R,C,side,h,whole):
    H=Counter(r['h'] for r in R if (f.q(r)!=h.partition('-')[0] if whole else r['h']!=h))
    p=Counter();q=Counter()
    for i,r in enumerate(R):
        if r['h'] not in H:continue
        E,*L=C[i]['v'][side]
        n=len(H)*H[r['h']]
        p[E[0]]+=X(1,n)
        for a,_ in L:q[a]+=X(1,n*len(L))
    assert sum(p.values())==sum(q.values())==1 and h not in H
    letters=f.src.s.PLAIN.pattern[1:-2]
    score={}
    for a in letters:
        x=p[a]*99*len(letters)+1
        score[a]=x/(x+q[a]*99*len(letters)+1)
    return score
def close(a,b):
    assert all(abs(float(k)-v)<1e-10 for k,v in zip(a,b,strict=True))
def metrics(x):
    a,b,c=x
    return a,b,c,a-c,b-c,b-a
def report(t,a):
    close(metrics(t),a[1])
    x,y,z=t
    if isinstance(x,float):
        if min(abs(x-z-.05),abs(y-z-(x-z)/3),abs(y-z-2*(x-z)/3))<1e-10:return False
    result='weak' if x-z<X(1,20) else 'interior' if y-z<=(x-z)/3 else 'edge' if y-z>=2*(x-z)/3 else 'middle'
    assert result==a[0]
    return True
def audit_panel(T,slot,z):
    def means(exact):
        h=defaultdict(list)
        for i,r in enumerate(T):h[r['h']].append(slot(i,exact))
        return {k:avg(v) for k,v in h.items()}
    H=means(False);slow=None
    def confirm(keys,entry):
        nonlocal slow
        if not keys:assert entry is None;return False
        if not report(avg([H[k] for k in keys]),entry):
            if slow is None:slow=means(True)
            assert report(avg([slow[k] for k in keys]),entry)
        return entry[0]==z['main'][0]
    confirm(H,z['main'])
    assert set(z['sheets'])==set(H)
    for h in H:confirm([h],z['sheets'][h])
    keys=set(H)|{f.q(r) for r in T}
    assert keys==set(z['omit'])
    passed=[confirm([k for k in H if x not in [k,k.split('-')[0]]],v) for x,v in z['omit'].items()]
    assert z['stable']==(all(passed) and z['main'][0] in ('edge','interior'))
def audit(B,Rc,w,Z,C=None):
    R=B[w]['R'];T=f.targets(B,w)
    if C is None:
        assert len(Z['draws'])==200
        for d in Z['draws']:
            for r,(a,k,b,c) in zip(T,d,strict=True):
                assert b!=c and all(R[i]['h']==r['h'] for i in (a,b,c)) and 0<k<R[a]['cuts']-1
    for side in (f.F if C is None else Z):
        for whole in ([False] if C is None else [False,True]):
            models={h:weights(R,Rc,side,h,whole) for h in sorted({r['h'] for r in T})}
            approx={h:{a:float(x) for a,x in v.items()} for h,v in models.items()}
            def scores(i,exact):
                return (models if exact else approx)[T[i]['h']]
            if C is not None:
                def target(i,exact):
                    E,*u=[scores(i,exact)[x] for x,n in C[i]['v'][side]]
                    k=T[i]['rank']
                    return E,u[k],(sum(u)-u[k])/(len(u)-1)
                audit_panel(T,target,Z[side]['whole_gathering' if whole else 'primary'])
                continue
            for h,t in approx.items():
                assert t==Z['models'][side][h]['rating']
                data=[Rc[i]['v'][side] for i,r in enumerate(R) if r['h']==h]
                pairs=[(len(u)-1,sum(t[a] for a,n in u[1:])) for u in data]
                edge=sum(t[u[0][0]] for u in data)/len(data)
                pooled=[(x+y)/(n+m) for (n,x),(m,y) in combinations(pairs,2)]
                close(metrics((edge,edge,sum(pooled)/len(pooled))),Z['analytic'][side][h][1])
                cuts=[]
                for v in data:
                    u=[t[a] for a,n in v[1:]]
                    cuts.append(avg([(u[i],sum(u[:i]+u[i+1:])/(len(u)-1)) for i in range(1,len(u)-1)]))
                close(metrics((edge,*avg(cuts))),Z['analytic'][side][h][0])
            for j in range(2):
                for d,panel in zip(Z['draws'],Z['panels'][side][j],strict=True):
                    def slot(i,exact):
                        t=scores(i,exact);a,k,b,c=d[i]
                        def val(ix):return [t[x] for x,n in Rc[ix]['v'][side]]
                        if j==0:
                            e,*u=val(a)
                            return e,u[k],(sum(u)-u[k])/(len(u)-1)
                        if side=='start':b,c=c,b
                        g,*u=val(b);e,*v=val(c)
                        return e,g,sum(u+v)/(len(u)+len(v))
                    audit_panel(T,slot,panel)
    if C is not None:return
    codes=('interior','edge')
    def outcome(a,j):
        n=codes.index(a) if a in codes else -1
        return int(n==j),int(n==1-j)
    def gate(v,t):
        a,b=map(sum,zip(*v))
        assert t['correct']==a and t['wrong']==b
        return a>=160 and b<=10
    for side in f.F:
        assert all([gate([outcome(t['main'][0],j) for t in L],Z['counts'][side][j])
                    for j,L in enumerate(Z['panels'][side])])==Z['passed'][side]
    joint=[]
    for i in range(2):
        for j in range(2):
            decisions=[]
            for x,y in zip(Z['panels']['end'][i],Z['panels']['start'][j],strict=True):
                a,b=outcome(x['main'][0],i);c,d=outcome(y['main'][0],j)
                decisions.append([a*c,max(b,d)])
            joint.append(gate(decisions,Z['profiles'][codes[i]+'/'+codes[j]]))
    assert all(joint)==Z['joint']
def gates():
    B=f.get('mask');Rc=f.get('reference')
    A={w:f.get('control_'+w) for w in f.W}
    for w in f.W:audit(B,Rc[w],w,A[w])
    return dict(allowed=[s for s in f.F if all(v['passed'][s] for v in A.values())],joint=all(v['joint'] for v in A.values()))
if __name__=='__main__':
    f.safe();f.check('pins');f.check('lock')
    if sys.argv[1:]==['controls']:
        t=gates();f.put('gates',t);print(t)
    elif sys.argv[1:]==['scores']:
        t=f.get('gates');assert t['allowed']
        for w in f.W:
            v=f.get('result_'+w);assert set(v)==set(t['allowed'])
            audit(f.get('mask'),f.get('reference')[w],w,v,f.get('positions')[w])
        print('allowed target checks passed')
    else:raise ValueError
