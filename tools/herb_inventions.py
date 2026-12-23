"""E2419 artificial comparisons. Inputs limited to sheet sizes."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import herb_match as m
from herb_frame import KEYS,OUT,need,VIEWS,ARMS,verify
verify('freeze.json')
meta=json.loads((OUT/'opportunity.json').read_bytes())['counts']
def table(w,a,c):return meta[w][a]['table'][c]['coverage']
sheets=[(j,h) for j,c in enumerate(KEYS) for h in sorted(table('IT','local',c))]
sizes=np.array([[[table(w,a,KEYS[j])[h][0] for j,h in sheets] for a in ARMS] for w in VIEWS])
need(len(sheets)==27 and (sizes[:,1]<=sizes[:,0]).all() and sizes.min()>0)
design=np.array([[[float(j==k and i!=drop) for i,(k,h) in enumerate(sheets)] for j in range(4)]
                 for drop in range(-1,len(sheets))])
design/=design.sum(axis=2,keepdims=True)
def assess(arr):
    norm=arr/arr.sum(axis=(1,2))[:,None,None]
    f=(design@norm.reshape(len(sheets),-1)).reshape(len(design),4,6,8)
    masses=f.sum(axis=3,keepdims=True)
    wt=1000*masses.min(axis=1)
    p=f/np.where(masses==0,1,masses)
    x=wt*(p[:,0]-p[:,1])
    y=p[:,2]-p[:,3]
    d=(x*y).sum(axis=(1,2))
    margins=[(wt*p[:,0]*y).sum(axis=(1,2)),(x*p[:,2]).sum(axis=(1,2))]
    v=0.
    for i,allowed in enumerate((f[0,2]+f[0,3])>0):
        n=sum(allowed)
        if n>1:
            v+=np.var(x[0,i,allowed])*np.var(y[0,i,allowed])*n*n/(n-1)
    return d,np.array(margins).T,v,(wt[0]>0).sum()
def test():
    for seed in range(3):
        arr=np.random.default_rng(seed).integers(0,3,(27,6,8))
        arr[19:,1,1:]=0
        arr[:16,2]=0
        if seed==1:arr[:,:,1:]=0;arr[:,0,0]+=1
        if seed==2:arr[:16,1:]=0;arr[16:,0]=0
        d,margin,var,_=assess(arr)
        bags={k:{} for k in KEYS}
        for (j,h),row in zip(sheets,arr):
            bags[KEYS[j]][h]={(z,t):int(row[z,t]) for z,t in zip(*row.nonzero())}
        for i in range(28):
            g=m.calculate(m.omit(bags,{sheets[i-1][1]} if i else set()),not i)
            np.testing.assert_allclose([d[i],*margin[i]],list(map(float,[g['D'],*g['margins']])),atol=1e-10)
            if not i:np.testing.assert_allclose(var,float(g['controls']['shape']['variance']),atol=1e-10)
    need(all((j in (0,2))==(q in (1,4)) for j,q in enumerate((1,19,4,13))))
def draw(case,index):
    rng=np.random.default_rng([20261221,2419,case,index])
    a=np.zeros((2,2,27,6,8),dtype=int)
    for i,(j,h) in enumerate(sheets):
        n=int(sizes[:,0,i].max())
        z=rng.choice(6,n,p=np.roll(np.arange(1,7),j)/21)
        raw=np.where(rng.random(n)<.55,j//2,rng.integers(8,size=n))
        if (case in (1,4) and j in (0,2)) or (case==2 and j in (1,3)) or case==3:
            raw[rng.random(n)<.40]={'q19':3,'q13':4}.get(m.quire(h),2) if case==3 else 2
        for v in range(2):
            t=np.where(rng.random(n)<.40,rng.integers(8,size=n),raw) if case==4 else raw
            for mask,k in enumerate(sizes[v,:,i]):
                a[v,mask,i]=np.bincount((8*z+t)[:k],minlength=48).reshape(6,8)
    need(np.array_equal(a.sum(axis=(3,4)),sizes))
    flags=[]
    for local,strict in a:
        d,mar,v,n=assess(local)
        s,b,_,q=assess(strict)
        need(n>=3 and q>0)
        # Abort near a decision boundary for exact resolution.
        need(min(abs(t) for t in [*d,*mar[0],v,d[0]**2-4*v,s[0],*b[0]])>1e-10)
        flags.append([d[0]>0,min(mar[0])>0,d[0]>0 and v>0 and d[0]**2>=4*v,
                      min(d[1:])>0,s[0]>0 and min(b[0])>0])
    return flags
def interval(k):
    p=k/100
    z=1.96
    d=z*(p*(1-p)/100+z*z/40000)**.5
    return [round((p+z*z/200+t*d)/(1+z*z/100),4) for t in (-1,1)]
if __name__=='__main__':
    test()
    for v in sizes:
        for a in v:print([round(1/sum(r*r/a),2) for r in design[0]])
    for case in range(5):
        flags=np.array([draw(case,i) for i in range(100)])
        summary={}
        for k,f in zip(('IT','ZL','both'),(flags[:,0],flags[:,1],flags.all(axis=1))):
            n=int(f.all(axis=1).sum())
            summary[k]=[f.sum(axis=0).tolist(),n,interval(n)]
        print(case,summary,flush=True)
        (OUT/f'invented{case}.json').write_text(json.dumps(dict(summary=summary,
            gates=flags.astype(int).tolist()),separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
