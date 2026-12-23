import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
"""Read-only verification. Class masks, aggregate geometry receipt and inventions only."""
import opens_copy,opens_models,opens_proxies,opens_disjoint,sp_capacity

def structural():
    sp_capacity.test();opens_disjoint.test();opens_proxies.checkwidth()
    M=mask();U=get('independent');P=get('proxies')
    for w,m in M.items():
        for k in ['F','G']:
            g=get('mask'+k)[w];B=make(m,k)
            assert B['T']==g['T'] and B['E']==list(map(tuple,g['E']))
            p=P[w+k];assert get('support'+k)[w]['N'][1:4]==p['total']
            assert sum(p['priority'].values())==p['total'][0]
            assert sum(p['venn'].values())==p['total'][0]
            assert sum(n for v,n in p['venn'].items() if '1' in v)==p['union']['all'][0]
            assert p['ordinary_clear']+p['ambiguous_no_cue']==p['venn']['000']
        for single in (True,False):
            X=defaultdict(lambda:[Counter(),Counter()])
            for i,v in enumerate(m):
                a=Counter((x['line'],x['seg']) for x in v['sites'])
                for t in v['sites']:
                    r=t['line']
                    if single and a[r,t['seg']]!=1:continue
                    for mode in ['rank','seg']:
                        X[mode,v['section'],v['var'],v['d'],t[mode],t['width'],t['offset']][r][i]+=1
            for mode in ['rank','seg']:
                D0=U[w+('single' if single else 'all')+mode]
                assert set(D0)=={'none'}|{z['d'] for z in m}|{q(z['h']) for z in m}
                for drop,u in D0.items():
                    n=within=same=0
                    Z={i:z['h'] for i,z in enumerate(m) if drop not in (z['d'],q(z['h']))}
                    for key,(a,b) in X.items():
                        if key[0]!=mode:continue
                        c,d=Counter(),Counter()
                        for i,j in a.items():
                            if i in Z:c[Z[i]]+=j;within+=j*b[i]
                        for i,j in b.items():
                            if i in Z:d[Z[i]]+=j
                        n+=sum(c.values())*sum(d.values())
                        same+=sum(j*d[h] for h,j in c.items())
                    assert [within,n-within,n-same]==[u[k][0] for k in ('within','across','apart')]
                    for k,(z,v,r) in u.items():assert z>=v>=r>=0

def factors():
    for w,x in get('moments').items():
        G=get('maskF')[w];T=G['T'];U=defaultdict(list)
        for i,j in G['E']:U[T[i]['h'],tuple(T[i]['o'])].append((i,j))
        V=Counter(h for h,a in U)
        C=Counter()
        for (h,a),pairs in U.items():
            r=F(x['den'],len(V)*V[h]*len(pairs))
            for i,j in pairs:C[i]+=r;C[j]-=r
        L=group(sorted(C),lambda i:tuple(T[i]['o']+T[i]['shape']))
        assert Counter(tuple(C[i] for i in r) for r in L.values())=={tuple(a):n for a,n,d in x['factors']}
        v=k=0
        for a,n,ds in x['factors']:
            for i,d in enumerate(ds):
                z=[sum(b) for b in itertools.combinations(a,i)]
                assert Counter(map(str,z))==d
                if i==len(a)//2:
                    m2=F(sum(t*t for t in z),len(z))
                    v+=n*m2;k+=n*(F(sum(t**4 for t in z),len(z))-3*m2*m2)
        assert list(map(F,x['moments']))==[1,0,v/x['den']**2,0,(k+3*v*v)/x['den']**4]

def simulation():
    opens_models.check()
    assert opens_copy.growth(F(3,4),9)==F(190195,262144)
    assert opens_copy.overlap(F(3,4),F(1,2))==F(21,32)
    for p,t in get('growth').items():
        Y=Counter();P=defaultdict(list)
        for i in range(40):
            z=get('curve'+p+'_'+str(i));assert set(z)==set(W)
            for w,v in z.items():
                n,*L=v['scores'];assert len(L)==199 and F(n,v['den'])==F(v['main'])
                P[w].append(F(v['main']))
                ok=25*n>=14*v['den'] and all(2*F(h)>1 for h in v['drop'].values()) and sorted(L)[-10]<n
                assert ok==v['hit'];Y[w]+=ok
            Y['joint']+=all(u['hit'] for u in z.values())
        assert dict(Y)=={w:r[0] for w,r in t.items()}
        for w in W:assert abs(float(mean(P[w]))-t[w][2][0])<1e-14
if __name__=='__main__':
    safe();check('lockF','lockG');structural();factors();simulation();print('H verified')
