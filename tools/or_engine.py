"""Exact equal-sheet scoring and ordered, single-attempt study stages."""
from or_scope import *
def avg(V):return sum(V,F())/len(V)
def weights(H):
    C=Counter(H);l=math.lcm(*C.values())
    return [l//C[h] for h in H],l*len(C)
def summarize(H,V):
    G=group(range(len(H)),H.__getitem__)
    S={h:avg([V[i] for i in L]) for h,L in G.items()}
    J={g:avg([x for h,x in S.items() if q(h)==g]) for g in set(map(q,H))}
    O={z:avg([x for h,x in S.items() if z not in (h,q(h))]) for z in set(H)|set(J) if any(z not in (h,q(h)) for h in H)}
    return dict(n=len(H),sheets=len(S),mean=float(avg(list(S.values()))),sheet={h:float(x) for h,x in S.items()},
                gathering={g:float(x) for g,x in J.items()},omit={k:float(x) for k,x in O.items()})
def rule(k,H,nums,den,draws):
    G=Counter();C=Counter(H)
    for h,x in zip(H,nums,strict=True):G[h]+=int(x)
    base=F(1,2) if k=='C' else F(0)
    S={h:F(G[h],den*c)-base for h,c in C.items()}
    Z=set(H)|set(map(q,H))
    keep=[sum((x for h,x in S.items() if z not in (q(h),h)),F()) for z in Z]
    real=base+avg(list(S.values()))
    upper=1+sum(x>=real for x in draws)
    cuts=[real>=(F(54,100) if k=='C' else F(1,20)),min(keep)>0,20*upper<=len(draws)+1]
    return dict(value=float(real),exact=str(real),ties=draws.count(real),rank=upper,gates=cuts,ok=all(cuts))
def assess(k,H,nums,den,draws,movement,real):
    Z=rule(k,H,nums,den,draws)
    Z.update(draws=list(map(str,draws)),movement=movement)
    Z['totals']={h:str(sum((F(int(nums[i]),den) for i in ids),F())/len(ids)) for h,ids in group(range(len(H)),H.__getitem__).items()}
    if real:
        V=[F(int(x),den) for x in nums]
        Z.update(display=summarize(H,V),scores=list(map(str,V)))
    return Z
def verify(k,H,Z,n):
    real=F(Z['exact']);D0=list(map(F,Z['draws']))
    assert len(D0)==n and Z['ties']==sum(a==real for a in D0)
    assert Z['rank']==n+1-sum(d<real for d in D0)
    assert Z['gates'][0]==(real*100>=(54 if k=='C' else 5))
    assert Z['gates'][2]==(Z['rank']<=((n+1)//20)) and Z['ok']==all(Z['gates'])
    T={k:F(x) for k,x in Z['totals'].items()}
    assert avg(list(T.values()))==real
    U=group(T, q)
    cut=F(1,2) if k=='C' else 0
    left=sum(x-cut for x in T.values())
    assert Z['gates'][1]==(left>max(max(x-cut for x in T.values()),max(sum(T[h]-cut for h in L) for L in U.values())))
    if 'scores' in Z:
        pair=list(zip(H,map(F,Z['scores']),strict=True))
        def direct(drop):
            c=Counter(h for h,x in pair if drop not in (h,q(h)))
            return sum(x/c[h] for h,x in pair if h in c)/len(c)
        assert direct(None)==real
        omitted={h:direct(h) for h in set(H)|set(map(q,H))}
        assert {k:float(v) for k,v in omitted.items()}==Z['display']['omit']
        assert Z['gates'][1]==(min(omitted.values())>(F(1,2) if k=='C' else 0))
def breakdown(h,V,keys):
    R={}
    for i,K in enumerate(keys):
        for k in K:R.setdefault(k,[]).append(i)
    def tab(I):
        H=[h[i] for i in I]
        w,d=weights(H)
        return [len(I),len(set(H))]+[float(sum(x*V[j][c] for x,j in zip(w,I))/d) for c in range(len(V[0]))]
    return {k:tab(I) for k,I in R.items()}
def gate(k,arms):
    books=[read(k+str(i)) for i in range(20)]
    ans={}
    for a in arms:
        ans[a]={}
        for w in [*W,'both']:
            T=[[b[a][u] for u in (W if w=='both' else [w])] for b in books]
            n=sum(all(t['ok'] for t in L) for L in T)
            ans[a][w]=[n,Wilson(n,20),[sum(any(not t['gates'][j] for t in L) for L in T) for j in range(3)],
                       [mean(t['value'] for L in T for t in L)] if w!='both' else []]
    return dict(cal=ans,passed=all(ans['null'][w][0]<=1 and ans['plant'][w][0]>=16 for w in [*W,'both']))
def run(k,arms,fun,test_fn):
    safe();cmd=sys.argv[1]
    if cmd=='test':
        test_fn();return
    guard('scope','intake','lock'+k)
    M=read('roster')
    if cmd=='cal':
        for i in range(20):
            key0=k+str(i)
            if not (D/(key0+'.json')).exists():
                save(key0,{a:fun(M,a,i) for a in arms});print(i,flush=True)
            for a,z in read(key0).items():
                for w in W:verify(k,None,z[w],39)
        G=gate(k,arms);print(G);save('gate'+k,G)
    elif cmd=='real':
        guard('pre'+k);assert gate(k,arms)==read('gate'+k)
        begin('measure'+k);Z=fun(M,'real',-1)
        save('out'+k,Z)
    else:raise ValueError
def sd(k,i,*parts):return rng('ordered22',k,i,*parts)
def decision(k):
    Z=read('out'+k)
    print(read('gate'+k)['passed'],[(w,Z[w]['value'],Z[w]['rank'],Z[w]['gates']) for w in W])
