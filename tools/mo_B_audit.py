"""Independent extent checks and diagnostics. Stored logits preserve extreme probabilities."""
import sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mo_B import *
def validate(t,n):
    if t['collapsed']:
        assert not t['ok']
        return
    z=t['changed'];assert len(z)==n
    count=sum(t['all']-v<=1e-10 for v,k in z)
    assert count+1==t['tail'] and t['ties']==sum(abs(v-t['all'])<=1e-10 for v,k in z)
    assert t['gates']==[t['all']>=.01,all(x>0 for x in t['omit'].values()),t['outside']>0,count+1<=(n+1)//20,t['movable']>0 and max(k for v,k in z)>0]
    assert all(t['gates'])==t['ok']
def calibration():
    C=get('maskB')
    out={}
    for name in (*W,'joint'):
        result=[]
        for k in range(3):
            V=[]
            for i in range(20):
                case=[]
                for w in W if name=='joint' else [name]:
                    obj=get('simB%s%d_%02d'%(w,k,i));assert obj['id']==[w,k,i]
                    t=obj['receipt'];validate(t,39);case.append(t)
                V.append(case)
            result.append([sum(all(t['ok'] for t in v) for v in V),*[sum(any(not t['gates'][j] for t in v) for v in V) for j in range(5)],sum(any(t['collapsed'] for t in v) for v in V)])
        out[name]=result
    return dict(counts=out,pass_cal=all(a[0]<=1 and b[0]>=16 and c[0]<=1 for a,b,c in out.values()))
def bysheet(R,ids,v):
    H=defaultdict(list)
    for i in ids:H[R[i]['h']].append(float(v[i]))
    return mean(mean(a) for a in H.values())
def ll(y,z):return -np.logaddexp(0,np.where(y==1,-z,z))/np.log(2)
def alt_plan(R,idx):
    for k in sorted({q(R[i]['h']) for i in idx}):
        U=[i for i in idx if q(R[i]['h'])!=k]
        held=[i for i in range(len(R)) if q(R[i]['h'])==k]
        H=Counter(R[i]['h'] for i in U)
        w=np.array([1/H[R[i]['h']] for i in U])
        w*=len(U)/sum(w)
        cols=[np.ones(len(R))]
        for field in ['chars','segments','doubt','width','n','certain','top']:
            for degree in ([1,2] if field in ('chars','segments','width','n') else [1]):
                x=np.array([r[field]**degree for r in R],dtype=float)
                mu=mean(x[U].tolist());sd=math.sqrt(sum((x[U]-mu)**2)/len(U))
                if np.ptp(x[U]):cols.append((x-mu)/sd)
        for field in ['kind','loc','section','var','d']:
            for a in sorted(set(R[i][field] for i in U)):cols.append([float(r[field]==a) for r in R])
        yield U,held,w,np.column_stack(cols)
def solve(P,y,L):
    out=np.zeros_like(y)
    for tr,te,w,A in P:
        X=A if L is None else np.column_stack((A,np.eye(25)[L]))
        T=X[tr];b=np.zeros(T.shape[1]);pen=np.eye(len(b));pen[0,0]=0
        for _ in range(80):
            z=T@b;p=.5+.5*np.tanh(z/2);d=w*p*(1-p)
            # Penalized iteratively reweighted least squares via normal equations
            lhs=pen+T.T@(d[:,None]*T)
            rhs=T.T@(d*z+w*(y[tr]-p))
            b1=np.linalg.solve(lhs,rhs)
            if max(abs(b-b1))<1e-9:b=b1;break
            b+= (b1-b)*min(1.,4/max(1.,max(abs(b1-b))))
        else:raise ArithmeticError
        out[te]=X[te]@b
    return out
def bounds(R,idx,a,b):
    Y=[u['y'] for u in R]
    vals=[ll(np.full(len(R),k),a)-ll(np.full(len(R),k),b) for k in [0,1]]
    per=[[v[i] for v in vals] if Y[i] is None else [vals[Y[i]][i]] for i in range(len(R))]
    return [bysheet(R,idx,list(map(fn,per))) for fn in (min,max)]
def diagnostics(R,t,common,w):
    validate(t,199)
    idx=[i for i,r in enumerate(R) if r['y']!=None]
    y=np.array([r['y'] or 0 for r in R],float);L=np.array(t['indices'])
    def audit(name,u):
        e=t[name+'_pred'];assert u==e['ids']
        P=list(alt_plan(R,u));b=solve(P,y,None);a=solve(P,y,L)
        ids=list(range(len(R))) if name=='all' else u
        for z,n in [(a,'added'),(b,'base')]:
            assert max(abs(z[ids]-np.array(e[n])[ids]))<1e-6
        assert abs(bysheet(R,u,ll(y,a)-ll(y,b))-t[name])<1e-8
        return P,np.array(e['base']),np.array(e['added'])
    audit('outside',[i for i in idx if q(R[i]['h'])!='q20'])
    P,b,a=audit('all',idx)
    assert {q(r['h']) for r in R}=={q(R[i]['h']) for i in idx}
    D0=ll(y,a)-ll(y,b)
    for k,v in t['omit'].items():
        assert abs(bysheet(R,[i for i in idx if k not in (R[i]['h'],q(R[i]['h']))],D0)-v)<1e-11
    cells=defaultdict(list)
    for i in idx:
        x=R[i];cells[x['h'],1 if x['width']<=3 else 2 if x['width']<=5 else 3].append(i)
    assert t['movable']==sum(len(z) for z in cells.values() if len(set(L[z]))>1)
    rand=rng('B','shuffle',w,None)
    for v,m in t['changed']:
        V=L.copy()
        for z in cells.values():
            z0=list(L[z]);rand.shuffle(z0);V[z]=z0
        assert sum(V!=L)==m
        gain=bysheet(R,idx,ll(y,solve(P,y,V))-ll(y,b))
        assert abs(v-gain)<1e-8 and (gain>=t['all']-1e-10)==(v>=t['all']-1e-10)
    H=defaultdict(list)
    for i in idx:H[R[i]['h']].append(i)
    mixed={h:I for h,I in H.items() if len(set(y[I]))==2}
    def rate(z):
        res={}
        for h,I in mixed.items():
            u=[.5 if z[i]==z[j] else float(z[i]>z[j]) for i in I for j in I if y[i]>y[j]]
            res[h]=[sum(u),len(u)]
        return dict(by=res,total=list(map(sum,zip(*res.values()))),equal=mean(v/n for v,n in res.values()))
    def stats(u):
        def ave(v):return bysheet(R,u,v)
        return [len(u),len(set(R[i]['h'] for i in u)),ave(ll(y,b)),ave(ll(y,a)),ave(D0),ave(y),ave(sigmoid(b)),ave(sigmoid(a)),ave((sigmoid(b)-y)**2),ave((sigmoid(a)-y)**2)]
    subsets={'all':idx,'prior':[i for i in idx if R[i]['prev']],'common':[i for i in idx if key(R[i]) in common],
        'strict':[i for i in idx if R[i]['quality']=='strict'],'mixed':[i for i in idx if R[i]['h'] in mixed]}
    for field,func in [('split',lambda r:r['label']),('gathering',lambda r:q(r['h']))]:
        for k in set(func(R[i]) for i in idx):subsets[field+' '+k]=[i for i in idx if func(R[i])==k]
    limits={}
    for k,include in [('all',lambda x:True),('page',lambda x:x=='last_indexed'),('other',lambda x:x!='last_indexed')]:
        u=[i for i,r in enumerate(R) if i in idx or include(r['why'])]
        limits[k]=[len(u),*bounds(R,u,a,b)]
    return dict(stats={k:stats(u) for k,u in subsets.items()},bounds=limits,base=rate(b),added=rate(a),
        prob=np.column_stack((sigmoid(b),sigmoid(a))).tolist())
def test():
    R=[dict(h=h,y=k) for h,k in zip('aabbb',[0,None,1,None,None])]
    a=np.arange(5.)-2;b=-a
    lo,hi=bounds(R,range(5),a,b)
    v=[]
    for j in itertools.product([0,1],repeat=3):
        y=np.array([0,j[0],1,j[1],j[2]])
        x=ll(y,a)-ll(y,b)
        v.append((mean(x[:2])+mean(x[2:]))/2)
    assert np.allclose([lo,hi],[min(v),max(v)])
if __name__=='__main__':
    safe();test()
    if sys.argv[1]!='test':
        check('lockB')
        if sys.argv[1]=='cal':
            out=calibration();put('gateB',out);print(out)
        elif sys.argv[1]=='real':
            M=get('maskB');common=set.intersection(*({key(r) for r in R if r['y']!=None} for R in M.values()))
            for w in W:put('auditB'+w,diagnostics(M[w],get('outB'+w),common,w))
        else:raise ValueError
