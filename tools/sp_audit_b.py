import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
import numpy as np
from collections import Counter
def expected(G):
    # Independent pairwise difference check using the training runs' slot weights
    T=G['T'];n=np.array([t['n'] for t in T]);m=max(max(t['pairs']) for t in T)+1
    X=np.array([np.bincount(t['pairs'],minlength=m) for t in T],float)
    M=defaultdict(list)
    for c in G['runs']:
        for i in c[:-3]:M[T[i]['q']].append(i)
    H=defaultdict(list)
    for g,L in M.items():
        active=[t['q']!=g for t in T];A=X[active].sum(axis=0)
        W=X/n[:,None]/(A+20)
        K=np.arange(len(T))
        a=np.asarray(L)
        rows=[]
        for lag in (1,2,3):
            i=(a[:,None]+K[:4-lag]).ravel();j=i+lag
            u=W[i]-W[j];b=u.sum(axis=1)*20/(A.sum()+2);u+=b[:,None]
            p=(.56*b)**2+.1491*((u**2)@A+1/n[i]+1/n[j])+2*.0225*(1-.6**lag)
            gain=u@X.T
            # variance of the training sum from successive Markov innovations
            for c in G['runs']:
                if not active[c[0]]:continue
                v=0
                for t in c[::-1]:
                    v=.6*v+gain[:,t];p+=.0225*(1 if t==c[0] else .64)*v*v
            rows.append(p.reshape(len(a),-1).mean(axis=1)/2)
        for k,val in zip(a,[-1,1.6,-.6]@np.array(rows)):H[T[k]['h']].append(val)
    return float(mean(mean(v) for v in H.values()))
def simulate(G,arm,k):
    r=rng('BB',arm,k);L=[]
    for run in G['runs']:
        state=r.randrange(2)
        for j,i in enumerate(run):
            if j:state^=int(r.random()<.20)
            p=.22 if arm=='null' else ([.07,.37][state] if arm=='plant' else .1+.24*j/(len(run)-1))
            L.append([int(r.random()<p) for _ in range(G['T'][i]['n'])])
    return L
def calc(G,Y,K,key,off=False):
    T=G['T'];I=[i for i,t in enumerate(T) if not off or t['q']!='q20']
    code=np.array(sum([t['pairs'] for t in T],[]));obs=np.array(sum(Y,[]))==1
    line=np.repeat(np.arange(len(T)),[t['n'] for t in T])
    g=np.array([t['q'] for t in T]);b=g[line]
    use=(b!='q20') if off else np.ones(len(b),bool)
    y=K['offP' if off else 'P'];p=np.zeros(len(T))
    for h in set(g[I]):
        fit=(b!=h)&use
        u=(obs[fit].sum()+1)/(fit.sum()+2)
        v=(np.bincount(code[fit&obs],minlength=code.max()+1)+20*u)/(np.bincount(code[fit],minlength=code.max()+1)+20)
        P=v[code];target=b==h
        err=(P-obs)**2
        assert np.max(np.abs(np.array(K['loss'][h])-[err[fit].mean(),err[target].mean()]))<1e-11
        p+=np.bincount(line,weights=P*target)/np.bincount(line)
    assert max(abs(y[i]-p[i]) for i in I)<1e-11
    residual=np.bincount(line,weights=obs)/np.bincount(line)-p
    runs=[c for c in G['runs'] if c[0] in I];a=np.array([i for c in runs for i in c[:-3]])
    names=np.array([T[i]['h'] for i in a])
    def z(X):
        def lag(j):
            return sum((X[a+k]-X[a+k+j])**2 for k in range(4-j))/(8-2*j)
        x,y,v=map(lag,(1,2,3));return np.array([y-x+.6*(y-v),y-x])
    def mm(X):return {h:X[:,names==h].mean(axis=1) for h in set(names)}
    M=mm(z(residual));x,t=np.mean(list(M.values()),axis=0)
    if off:
        assert abs(K['diagnostics']['refit'][2]-x)<1e-11
        return
    assert abs(K['main']-x)+abs(K['raw']-t)<1e-11
    drops={h:mean(v[0] for l,v in M.items() if l!=h and q(l)!=h) for h in set(M)|set(map(q,M))}
    assert set(drops)==set(K['drop']) and max(abs(v-K['drop'][h]) for h,v in drops.items())<1e-11
    cnt=0
    freq=Counter(names)
    W=np.array([1/len(M)/freq[h] for h in names])
    for d,r0 in enumerate(K['ref']):
        r=rng('shuffleB',key,d);v=residual.copy()
        for c in runs:
            u=list(residual[c[1:-1]]);r.shuffle(u);v[c[1:-1]]=u
        e=z(v)[0]@W
        assert abs(e-r0)<1e-11
        cnt+=e>=x-1e-12
    assert len(K['ref'])==(199 if key=='actual' else 39)
    g=[x>=.0004,t>0,min(drops.values())>0,cnt<=(9 if key=='actual' else 1)]
    assert g==K['gates'] and bool(all(g))==K['hit']
def controls():
    check('lockB');V=get('graphB');result={};passed=True;files=[]
    for arm in ('null','plant','drift'):
        R=[]
        for k in range(40):
            name='simB'+arm+str(k);files.append(name)
            Z=get(name)
            for w,G in V.items():calc(G,simulate(G,arm,k),Z[w],(arm,k))
            R.append(Z)
        result[arm]={}
        for w0 in [*W,'joint']:
            w1=W if w0=='joint' else [w0]
            n=sum(all(z[w]['hit'] for w in w1) for z in R)
            result[arm][w0]=dict(n=n,interval=wilson(n),fails=[sum(any(not z[w]['gates'][i] for w in w1) for z in R) for i in range(4)],
                                 main=[mean(z[w]['main'] for z in R) for w in w1])
            if arm!='drift':passed &= n>=32 if arm=='plant' else n<=2
        print(arm,result[arm],flush=True)
    put('calB',dict(summary=result,passed=passed))
    put('auditB',{str((D/(name+'.json')).relative_to(s.ROOT)):hashlib.sha256((D/(name+'.json')).read_bytes()).hexdigest() for name in files+['calB']})
def result():
    check('lockB','auditB')
    for w,G in get('graphB').items():
        for v in (False,True):calc(G,get('valuesB')[w],get('resultB')[w],'actual',v)
def positive():
    for w,G in get('graphB').items():
        x=expected(G)
        assert x>0 and abs(x-get('expectedB')[w][-1])<1e-12
        print(w,x)
if __name__=='__main__':
    safe();{'positive':positive,'controls':controls,'result':result}[sys.argv[1]]()
