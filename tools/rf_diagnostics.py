"""Fixed held probabilities only. Counts supplied to placement after forecasting."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rf_B import *
def extrema(V):
    return [sum(min(x) for x in V),sum(max(x) for x in V)]
def rank(z,ids,y):
    p=[i for i in ids if y[i]];n=[i for i in ids if not y[i]]
    hits=sum(.5 if z[i]==z[j] else float(z[i]>z[j]) for i in p for j in n)
    cut=sorted((z[i] for i in ids),reverse=True)[len(p)-1]
    rem=len(p)-sum(z[i]>cut for i in ids)
    win=sum(z[i]>cut for i in p)+rem*sum(z[i]==cut for i in p)/sum(z[i]==cut for i in ids)
    return [hits,len(p)*len(n),win,len(p)]
def diagnostic(w,R,y,other):
    c=get('outB'+w);t=c['main_fit'];b=np.array(t['base']);a=np.array(t['added'])
    Y=np.array(y);idx=list(range(len(R)))
    J=[(u['p'],u['n']) for u in R];H=group(idx,lambda i:R[i]['h'])
    common=[i for i in idx if J[i] in other];discord=[i for i in common if y[i]!=other[J[i]]]
    G={'all':idx,'common':common,'discord':discord,'agree':[i for i in common if i not in discord]}
    mixed={h for h,T in H.items() if len(set(Y[T]))==2}
    for i,u in enumerate(R):
        v=u['values']
        for k,keep in [('strict',u['strict']),('nonshort',v['a']>=v['b']),('mixed',u['h'] in mixed),('outside',q(u['h'])!='q20'),
             ('positive N' if v['N'] else 'zero N',True),('break' if y[i] else 'inside',True),(u['label'],True),
             (u['h'],True),(q(u['h']),True)]: 
            if keep:G.setdefault(k,[]).append(i)
    def stats(ids,b,a):
        if not ids:return None
        V=group(ids,lambda i:R[i]['h'])
        def avg(x):return mean(float(x[L].mean()) for L in V.values())
        l=-terms(Y,b);m=-terms(Y,a)
        B=sigmoid(b);A=sigmoid(a)
        return [len(ids),sum(y[i] for i in ids),len(V),avg(l),avg(m),avg(l-m),avg(Y),avg(B),avg(A),avg((B-Y)**2),avg((A-Y)**2)]
    probs=np.column_stack([sigmoid(b),sigmoid(a)]).tolist()
    out={k:stats(L,b,a) for k,L in G.items()}
    V=[v[5] for k,v in out.items() if k in H];r=rng('rfB','boot',w)
    bs=sorted(mean(r.choices(V,k=len(V))) for _ in range(2000))
    Z=[terms(np.full(len(y),j),a)-terms(np.full(len(y),j),b) for j in [0,1]]
    shared={}
    for i,k in enumerate(J):
        d=len(H[R[i]['h']])*len(H)
        shared[k]=[float(z[i])/d for z in Z] if i in discord else [float(Z[y[i]][i])/d]*2
    assert abs(sum(shared[k][y[i]] for i,k in enumerate(J))-c['main'])<1e-10
    pages=group(idx,lambda i:R[i]['p']);places={}
    for p,L in pages.items():
        if len(set(Y[L]))==2:
            h=R[L[0]]['h']
            places.setdefault(h,{})[p]=[rank(z,L,y) for z in ([-u['values']['a'] for u in R],b,a)]
    hand={}
    z=c['hand_fit']
    for d,unknown in z['unknown'].items():
        ids=[i for i,u in enumerate(R) if u['d']==d];sheets={R[i]['h'] for i in ids}
        hand[d]=dict(unknown=unknown,removed=sum(u['h'] in sheets for u in R),
            result=stats(ids,np.array(z['base']),np.array(z['added'])) if unknown!='unsupported' else None)
    part=group(idx,lambda i:R[i]['d'])
    for d,L in part.items():
        hand[d]['main_contribution']=sum(shared[J[i]][y[i]] for i in L)
        hand[d]['weight']=sum(1/len(H[R[i]['h']]) for i in L)/len(H)
    return dict(probabilities=probs,stats=out,bootstrap=[bs[49],bs[1949]],bounds=extrema(shared.values()),rank=places,hand=hand,
        discord={str(J[i]):shared[J[i]] for i in discord}),shared
def joint(A,B):
    return extrema([[sum(t.get(k,[0,0])[j] for t in [A,B])/2 for j in range(2)] for k in A.keys()|B.keys()])
def test():
    a={1:[1,3],2:[2,1],3:[1,1]};b={1:[3,0],2:[0,2]}
    t=[sum(a[k][j]+b[k][j] for k,j in enumerate(pair,1))/2+.5 for pair in itertools.product(range(2),repeat=2)]
    assert joint(a,b)==[min(t),max(t)] and rank([1,1],[0,1],[0,1])==[.5,1,.5,1]
if __name__=='__main__':
    safe();test()
    if sys.argv[1]=='produce':
        check('lockB');assert get('auditB')['ok']
        R=get('baseB');Y=get('outcomes');Z={};terms0=[]
        for j,w in enumerate(W):
            b=W[1-j];other={(u['p'],u['n']):t for u,t in zip(R[b],Y[b])}
            Z[w],V=diagnostic(w,R[w],Y[w],other);terms0.append(V)
        Z['joint']=joint(*terms0)
        put('supplement',Z)
    else:assert sys.argv[1]=='test'
