"""T. Frozen masks and invented binary variables, no response reader."""
from pathlib import Path
import sys,hashlib,json,itertools,math
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import length_mass as m
from length_wrap import interval
f=m.f
def rand(*args):return np.random.default_rng(int(hashlib.sha256(repr(('Q-T01',args)).encode()).hexdigest(),16))
def law(p):
    return 1/(1+np.exp(-p))
def direct(R,E,index,Y):
    # Second evaluation by sort, per-edge signed differences and nested means.
    F=sorted((R[a]['classes'][c-4],tuple(R[a]['stratum']),index[a,c],index[b,d]) for (a,c),(b,d) in E)
    levels=[]
    for key,group in itertools.groupby(F,lambda e:e[0]):
        cells=[]
        for h,g in itertools.groupby(group,lambda e:e[1]):
            pairs=list(g)
            cells.append(sum((Y[a]-Y[b] for _,_,a,b in pairs))/len(pairs))
        levels.append(sum(cells)/len(cells))
    return sum(levels)/len(levels)
def score(R,E,index,Y):
    coeff=m.coef(m.cells(R,E))
    z=np.zeros(len(index))
    for t,v in coeff.items():z[index[t]]=float(v)
    a=z@Y
    b=direct(R,E,index,Y)
    assert np.max(np.abs(b-a))<1.e-11
    return a,coeff
def evaluate(R,E,sites,pooled,mode,w,phase,n):
    idx={t:i for i,t in enumerate(sites)}
    a=np.array([R[i]['m'] for i,c in sites]);left=np.array([c for i,c in sites])
    gather=sorted({R[i]['h'].split('-')[0] for i,c in sites})
    groups={}
    for r in R.values():groups.setdefault(tuple(r['stratum']),[]).append(r['m'])
    centered=a-np.array([np.mean(groups[tuple(R[i]['stratum'])]) for i,c in sites])
    edge=np.minimum(left,a-left)<=8
    def matrix(key,labels):
        shared=mode=='paired' and key!='context'
        universe=pooled[key] if shared else sorted(set(labels))
        order={v:i for i,v in enumerate(universe)}
        vals=[]
        for j in range(n):
            r=rand(phase,mode,'shared' if shared else w,key,j)
            vals.append((r.random if key=='site' else r.standard_normal)(len(order)))
        return np.stack(vals,axis=1)[[order[t] for t in labels]]
    eta=(-1+matrix('context',[R[i]['classes'][c-4] for i,c in sites])
         +.35*matrix('sheet',[R[i]['h'] for i,c in sites])+.5*matrix('row',[i for i,c in sites]))
    u=matrix('site',sites)
    probs=law(np.hstack([eta,eta+edge[:,None],eta-.08*centered[:,None]]))
    Y=np.hstack([u,u,u])<probs
    data=np.hstack([Y.astype(float),probs])
    out={};calls=np.ones(3*n,dtype=bool)
    for q in ['all']+gather:
        V=[(x,y) for x,y in E if R[x[0]]['h'].split('-')[0]!=q and R[y[0]]['h'].split('-')[0]!=q]
        assert V
        v,co=score(R,V,idx,data)
        delta=v[:3*n]-(.05 if q=='all' else 0)
        pos=delta>=0 if q=='all' else delta>0
        for j in np.where(abs(delta)<1e-10)[0]:
            val=sum(vv for t,vv in co.items() if Y[idx[t],j])
            pos[j]=val>=m.F(1,20) if q=='all' else val>0
        calls &=pos
        out[q]=dict(stat=v[:3*n].reshape(3,n).tolist(),mean=v[3*n:].reshape(3,n).tolist(),passes=pos.reshape(3,n).tolist())
    return dict(calls=calls.reshape(3,n).tolist(),tables=out),u
def test():
    # Unequal cells, one short and long site repeated, middle can have zero weight.
    R={str(i):dict(m=8*i+8,stratum=[int(i>=3)],classes=[0,1]) for i in range(5)}
    E=[((str(i),4),(str(j),4)) for i,j in [(0,1),(1,2),(0,2),(3,4)]]+[(('0',5),('1',5))]
    idx={t:i for i,t in enumerate(sorted({t for e in E for t in e}))}
    p=np.linspace(.17,.73,len(idx))
    data=np.array(list(itertools.product([0.,1.],repeat=len(idx)))).T
    actual,_=score(R,E,idx,data)
    expected,_=score(R,E,idx,p)
    mass=np.prod(np.where(data,p[:,None],1-p[:,None]),axis=0)
    assert abs(sum(mass)-1)<1e-12 and abs(expected-actual@mass)<1e-12
def run(mode,phase):
    assert f.bind()==f.read('pins')
    frame=f.read('frame');data={};pool={k:set() for k in ['site','row','sheet']}
    for w in f.W:
        R=frame[w]['rows'];E,_=f.offers(R)
        S=sorted({t for e in E for t in e})
        pool['site'].update(S);pool['row'].update(i for i,c in S);pool['sheet'].update(R[i]['h'] for i,c in S)
        data[w]=(R,E,S)
    pool={k:sorted(p) for k,p in pool.items()}
    z={};uu=[]
    for w in f.W:
        t,u=evaluate(*data[w],pool,mode,w,phase,40)
        z[w]=t
        uu.append(dict(zip(data[w][-1],u,strict=True)))
    for address in uu[0].keys()&uu[1].keys():assert np.array_equal(uu[0][address],uu[1][address])==(mode=='paired')
    return z
def summary(z):
    both=np.ones((3,40),dtype=bool)
    for w in f.W:
        rec=z[w];rows=rec['tables']
        calls=np.all([x['passes'] for x in rows.values()],axis=0)
        assert calls.tolist()==rec['calls']
        both &=calls
        v=np.array(rows['all']['stat']);a=np.array(rows['all']['mean'])
        print(w,[(int(k),interval(int(k))) for k in calls.sum(axis=1)],'observed and expected',v.mean(1),a.mean(1),'raw',np.sum(v>=.05,axis=1),flush=True)
    print('joint',[(int(k),interval(int(k))) for k in both.sum(axis=1)],flush=True)
if __name__=='__main__':
    f.safe();test()
    if sys.argv[1:]!=['test']:
        op,mode=sys.argv[1:];assert mode in ['paired','independent']
        k='choice-'+mode
        if op=='held':
            (f.D/(k+'.start')).touch(exist_ok=False)
            f.put(k,run(mode,'held'))
        else:assert op=='check'
        summary(f.read(k))
