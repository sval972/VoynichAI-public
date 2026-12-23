"""Fixed E2425 operations. Exclusive receipts, no trial selection."""
import sys,os,time,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from itertools import groupby
from collections import Counter
import ahead_frame as a,ahead_predict as m,ahead_grade as g
ARMS=('planted','null','position','style')
def make(v,h,f):
    C=list(a.forward(v,h,f))
    return C,a.grades(v,C)
def synthetic(v,C,G,i):
    generated={k:{} for k in ARMS}
    use={c.key:c for c in C}
    for page,it in groupby(v,key=lambda x:x.page):
        style=int(m.rng('initial',i,page).integers(2))
        for j,r in enumerate(it):
            if j and m.rng('flip',i,*r.key).random()<.1:style^=1
            if r.key not in use: continue
            c=use[r.key]
            y=G[r.key][0]
            R=m.rng('slot',i,*r.key)
            for k,p in zip(ARMS,[.5 if y is None else .8 if y else .2,.5,.8 if c.k==1 or r.number>20 else .2,.8 if style else .2]):
                def token(j):
                    u,v=R[j]
                    return 'abcdefgh'[int(8*u)]+('uv' if v<p else 'xy')+'ijklmnop'[int(8*u)]
                if k==ARMS[0]: R=R.random((r.n,2))
                generated[k][r.view,r.key]=tuple(token(j) for j in r.ids)
    return generated
def stream(cases,bank):
    for c in cases: yield m.features(c,bank[c.row.view,c.key])
def forecast(C,G,bank,tag,cache):
    rows={}
    logs=[]
    for j in range(5):
        held=[c for c in C if c.fold==j]
        train=[c for c in C if c.fold!=j and G[c.key][0]!=None]
        assert not ({c.row.sheet for c in train}&{c.row.sheet for c in held})
        pred,z,cache[j]=m.fold(list(stream(train,bank)),[G[c.key][0] for c in train],stream(held,bank),(tag,j),cache.get(j))
        rows.update((c.key,p) for c,p in zip(held,pred,strict=True))
        logs.append(z)
    assert len(rows)==len(C)
    P=np.array([rows[c.key] for c in C])
    P.setflags(write=False)
    return P,logs
def seal(name,cases,result):
    with (a.OUT/(name+'.npz')).open('xb') as f:
        np.savez_compressed(f,ids=np.array([str(c.key) for c in cases]),P=result)
def run(C,G,bank,tag,cache,shared=None,save=None,recipe=False):
    jobs={'all':C}
    if not recipe:jobs['reduced']=[c for c in C if a.q(c.row)!='q20']
    pred={}
    for k,B in jobs.items():
        pred[k]=forecast(B,G,bank,(tag,k),cache.setdefault(k,{}))
        if save:seal(save+'_'+k,B,pred[k][0])
    out={}
    for k,B in jobs.items():
        P,logs=pred[k]
        z=g.summarize(B,G,P,save!=None,shared)
        g.audit(B,G,P,z)
        z['log']=logs
        if not save:
            z=dict(gains=z['gains'],beats=z['beats'],matched=z['matched'],sheet=z['sheet'],gathering=z['gathering'],
                   max_gradient=max(i['gradient'] for i in logs),movement=[sum(t['changed']) for t in logs])
        out[k]=z
    if not recipe:
        out['checks']=g.checks(out['all'],out['reduced'])
        out['call']=all(out['checks'].values())
    return out
def control(i,v,h,f):
    start=time.monotonic()
    out={k:{} for k in ARMS}
    for w in a.V:
        C,G=make(v[w],h,f)
        cache={}
        for k,bank in synthetic(v[w],C,G,i).items():
            out[k][w]=run(C,G,bank,(i,w),cache)
    a.put(f'case{i:02}',out)
    print('verified',i,round(time.monotonic()-start,2),flush=True)
def calibration():
    out={}
    for k in ARMS:
        data=[a.load(f'case{i:02}')[k] for i in range(20)]
        counts={w:sum(t[w]['call'] for t in data) for w in a.V}
        counts['joint']=sum(all(t[w]['call'] for w in a.V) for t in data)
        out[k]=dict(calls=counts,passes=counts['joint']>=16 if k==ARMS[0] else max(counts.values())<=1,
                    failures={w:Counter(j for t in data for j,b in t[w]['checks'].items() if not b) for w in a.V})
    return out
def recipe():
    import paragraph_distance_cases as d
    ix=d.directions()
    v,bank=d.cook(ix,False)
    # Retain full original chapter numbering III to XXXVI.
    h={k:None for k in ix}
    f={k:i%5 for i,k in enumerate(ix,3)}
    c,y,s=a.summarize(v,h,f)
    assert len(v)==sum((len(t)+7)//8 for chapter in ix.values() for t in chapter)
    z=run(c,y,bank,'recipe',{},save='recipe',recipe=True)
    a.put('recipe',dict(inventory=s,result=z))
    print(s['totals'],z['all']['gains'][0])
def native():
    assert a.load('calibration')==calibration()
    v,h,f=a.layout()
    bank=a.words(v)
    data={w:make(v[w],h,f) for w in a.V}
    shared=set.intersection(*({k for k,(y,_) in G.items() if y!=None} for _,G in data.values()))
    assert len(shared)==1558
    result={}
    for w,(C,G) in data.items():
        assert a.support(C,{k for k,(y,_) in G.items() if y!=None},bank)==a.load('support')[w]['folds']
        result[w]=run(C,G,bank,w,{},shared,w)
        a.put(w,result[w])
    print('both sealed and checked')
def main():
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode): raise RuntimeError
    a.verify(a.load('lock'))
    a.verify(a.load('admission'))
    task=sys.argv[1]
    if task=='batch':
        v,h,f=a.layout()
        for i in range(*map(int,sys.argv[2:])):
            assert 0<=i<20
            (a.OUT/f'case{i:02}.start').touch(exist_ok=False)
            control(i,v,h,f)
    elif task=='calibration':
        z=calibration()
        a.put('calibration',z)
        print(z)
    elif task in ('recipe','native'):
        (a.OUT/(task+'.start')).touch(exist_ok=False)
        (recipe if task=='recipe' else native)()
    else:raise ValueError
if __name__=='__main__':main()
