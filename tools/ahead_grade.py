"""Post-seal arithmetic only. Every omission except the designated refit holds fits fixed."""
import sys,math
from pathlib import Path
from collections import Counter,defaultdict
from statistics import fmean
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ahead_frame import q
def matched(C,y,p):
    groups=defaultdict(list)
    for i,c in enumerate(C):
        if y[i]!=-1: groups[c.cell].append(i)
    out={}
    for label in ('all','earlier','later'):
        separation=Counter()
        sheets=defaultdict(list)
        for ii in groups.values():
            wins=[]
            for a in ii:
                if y[a]!=1: continue
                for b in ii:
                    if y[b]!=0: continue
                    d=C[b].row.number-C[a].row.number
                    if label!='all' and (label=='earlier')!=(d>0): continue
                    separation[str(abs(d))]+=1
                    wins.append(.5+.5*np.sign(p[a,:2]-p[b,:2]))
            if wins: sheets[C[ii[0]].row.sheet].append(np.mean(wins,axis=0))
        z=[np.mean(t,axis=0) for t in sheets.values()]
        out[label]=dict(separation=separation,sheets=len(z),cells=sum(map(len,sheets.values())),
                        credit=np.mean(z,axis=0).tolist() if z else None)
    return out
def bounds(C,y,p):
    # log probabilities for every possible binary completion. Preserve one common answer.
    x=np.log2(np.stack((1-p,p),axis=1))
    x=np.concatenate((x[:,:,:2],x[:,:,1:2]-x[:,:,:1],x[:,:,1:2]-x[:,:,2:]),axis=2)
    lo=x[np.arange(len(C)),y].copy()
    hi=lo.copy()
    lo[y<0]=x[y<0].min(axis=1)
    hi[y<0]=x[y<0].max(axis=1)
    b=defaultdict(list)
    for i,c in enumerate(C): b[c.row.sheet].append(i)
    return [np.mean([m[t].mean(axis=0) for t in b.values()],axis=0).tolist() for m in (lo,hi)]
def summarize(C,Y,P,details=True,shared=None):
    y=np.array([-1 if Y[c.key][0]==None else Y[c.key][0] for c in C])
    p=np.clip(P,.001,.999)
    assert len(C)==len(set(c.key for c in C))==len(p) and np.isfinite(p).all() and np.all((P>=0)&(P<=1))
    loss=-np.log2(np.where(y[:,None]==1,p,1-p))
    b=defaultdict(list)
    for i,c in enumerate(C):
        if y[i]!=-1: b[c.row.sheet].append(i)
    H=sorted(b)
    L=np.array([loss[b[h]].mean(axis=0) for h in H])
    g=L[:,0:1]-L[:,1:]
    full=g.mean(axis=0)
    om={h:float(np.delete(g[:,0],i).mean()) for i,h in enumerate(H)} if len(H)>1 else {}
    Q=[q(C[b[h][0]].row) for h in H]
    oq={u:float(np.mean(g[np.array(Q)!=u,0])) for u in sorted(set(Q))} if len(set(Q))>1 else {}
    info=dict(losses=L.mean(axis=0).tolist(),gains=full.tolist(),beats=int(np.sum(full[0]>full[1:])),
              sheet=om,gathering=oq,matched=matched(C,y,p),graded=sum(map(len,b.values())),marks=int(np.sum(y==1)))
    if details:
        def subset(iis):
            a=[v for v in iis if v]
            return [sum(map(len,a)),len(a),float(np.mean([np.mean(loss[i,0]-loss[i,1]) for i in a])) if a else None]
        info.update(bounds=bounds(C,y,p),
             Brier=np.mean([np.mean((p[ii,:2]-y[ii,None])**2,axis=0) for ii in b.values()],axis=0).tolist(),
             bootstrap=np.quantile(np.random.default_rng(242522).choice(g[:,0],(4000,len(H))).mean(axis=1),[.025,.975]).tolist(),
             bysheet={h:[len(b[h]),int(sum(y[b[h]])),float(g[i,0])] for i,h in enumerate(H)},
             split={s:subset([[i for i in ii if C[i].row.label==s] for ii in b.values()]) for s in sorted({c.row.label for c in C})},
             common=subset([[i for i in ii if C[i].key in shared] for ii in b.values()]) if shared else None)
        info['bins']=[]
        for j in range(2):
            bins=[]
            for k in range(10):
                t=(y>=0)&((10*p[:,j]).astype(int)==k)
                bins.append([int(sum(t)),float(sum(p[t,j])),int(sum(y[t]))])
            info['bins'].append(bins)
    return info
def checks(a,r):
    m=a['matched']['all']['credit']
    return dict(gain=a['gains'][0]>=.005,disruption=a['beats']>=38,sheet=min(a['sheet'].values())>0,
                gathering=min(a['gathering'].values())>0,refit=r['gains'][0]>0,matched=m!=None and m[1]>m[0])
def audit(C,Y,P,out):
    # Separate scalar loop with pair order derived from chronological combinations.
    from itertools import combinations
    by=defaultdict(list)
    cells=defaultdict(list)
    for c,pp in zip(C,P,strict=True):
        y=Y[c.key][0]
        if y is None:continue
        row=[min(.999,max(.001,float(v))) for v in pp]
        by[c.row.sheet].append([math.log2(v if y else 1-v) for v in row])
        cells[(c.row.sheet,c.row.page,c.row.zone,c.k)].append((y,row))
    score={s:[fmean(x) for x in zip(*t)] for s,t in by.items()}
    same=lambda a,b:np.testing.assert_allclose(a,b,rtol=0,atol=2e-12)
    means=[fmean(x) for x in zip(*score.values())]
    same([-v for v in means],out['losses'])
    same([v-means[0] for v in means[1:]],out['gains'])
    assert sum(v<means[1] for v in means[2:])==out['beats']
    for kind,fun in [('sheet',lambda s:s),('gathering',lambda s:s.split('-')[0])]:
        for k,v in out[kind].items():
            same(v,fmean(z[1]-z[0] for s,z in score.items() if fun(s)!=k))
    for k in ('earlier','later','all'):
        credits=defaultdict(list)
        for (s,*_),t in cells.items():
            diff=[[(a[j]-b[j])*(l-r) for j in range(2)] for (l,a),(r,b) in combinations(t,2)
                  if l!=r and (k=='all' or (k=='earlier')==bool(l))]
            if diff:
                credits[s].append([fmean(.5 if d==0 else float(d>0) for d in x) for x in zip(*diff)])
        if credits:
            same([fmean(fmean(row[j] for row in t) for t in credits.values()) for j in range(2)],out['matched'][k]['credit'])
    if 'bounds' in out:
        for sense,fun in enumerate((min,max)):
            total=defaultdict(list)
            for c,pp in zip(C,P):
                y=Y[c.key][0]
                z=[min(.999,max(.001,float(x))) for x in pp]
                vals=[]
                for a in [y] if y!=None else [0,1]:
                    v=[math.log2(t if a else 1-t) for t in z]
                    vals.append(v[:2]+[v[1]-v[0]]+[v[1]-x for x in v[2:]])
                total[c.row.sheet].append(list(map(fun,zip(*vals))))
            same([fmean(fmean(r[j] for r in t) for t in total.values()) for j in range(P.shape[1]+1)],out['bounds'][sense])
