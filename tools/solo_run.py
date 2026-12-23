"""Separate process stages. No answers in forecast stage, no fitting in grade stage."""
from pathlib import Path
import sys,time,hashlib,json
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import solo_frame as a,solo_vote as v,solo_grade as g
from solo_limits import power
ARMS=('strong','fair','single','sheet','weak')
def project(rows,stage):
    E=[];T=[];A=[]
    for w in a.V:
        bank=[r for r in rows if r.w==w]
        B,D,U,_=a.blind(bank)
        assert a.decode(w)==(B,D,U)
        E.append(D);A.append(U)
        if stage=='single':
            S=v.single(bank)
            assert [a.replace(b,labels=tuple(sorted(b.labels))) for b in S]==B
            strict=v.single([r for r in bank if r.rule=='strict'])
            T.append(v.package(S,D,('native',w),strict,True))
        elif stage=='order':
            T.append(v.answers(bank,D))
        else:raise ValueError
    return E,T,A
def controls(j):
    start=time.monotonic()
    tab={}
    E=[];A=[];plans=[];orders=[]
    for w in a.V:
        b,d,u=a.decode(w)
        E.append(d);A.append(u)
        plans.append({arm:v.package(v.assign(b,arm,j),d,('toy',w,j),audit=(j==0 and arm=='strong')) for arm in ('strong','fair','sheet')})
        orders.append({arm:v.invented_orders(d,arm,j) for arm in ARMS})
    for arm in ARMS:
        tag=arm if arm in ('sheet','fair') else 'strong'
        z=g.both(A,E,[p[tag] for p in plans],[t[arm] for t in orders],False)
        assert all(z[w]['primary'][0]==a.load('support')[w]['all']['counts'][2] for w in a.V)
        tab[arm]=z
    a.save(f'sim{j:02}',tab)
    print('complete',j,round(time.monotonic()-start,1),flush=True)
def calibration():
    results=[a.load(f'sim{j:02}') for j in range(20)]
    z={}
    for arm in ARMS:
        t=[r[arm] for r in results]
        n={w:sum(x[w]['passed'] for x in t) for w in a.V}
        n['both']=sum(x['joint'] for x in t)
        z[arm]=dict(primary=n,robust=sum(x['robust'] for x in t),combined=sum(x['robust'] and x['joint'] for x in t),
             funnel={w:[sum(all(r[w]['checks'][k] for k in ('credit','disrupted','stable','reduced')[:i]) for r in t) for i in range(1,5)] for w in a.V})
    z['calibrated']=z['strong']['primary']['both']>=16 and all(max(z[t]['primary'].values())<=1 for t in ('fair','single','sheet'))
    return z
def native(stage):
    assert a.load('calibration')==calibration()
    if stage=='single':
        assert not (a.D/'order.start').exists()
        _,T,_=project(a.read()[0],stage)
        for w,t in zip(a.V,T):
            z=a.load('support')[w]
            for k,key in [('all','full'),('strict','strict'),('reduced','reduced')]:
                assert sum(p!=None for p in t[key])==z[k]['counts'][2]
        a.save('predictions',T)
        a.save('seal',{'reports/solo/predictions.json':hashlib.sha256((a.D/'predictions.json').read_bytes()).hexdigest()})
        print('sealed',[(len(t['full']),sum(p!=None and not p[0][0] for p in t['full'])) for t in T])
    else:
        assert stage=='order'
        a.verify(a.load('seal'))
        T=a.load('predictions')
        E,Y,A=project(a.read()[0],stage)
        a.save('orders',Y)
        z=g.both(A,E,T,Y,True)
        a.save('result',z)
        print('assessed',z['joint'],z['robust'])
def external(tag):
    if tag=='Farmer':
        import sheet_pair_recipes as r
        records=r.source()
        stream=[x for i,W in records for x in W]
        assert len(records)==688 and len(stream)==32536
    else:
        from sheet_pair_prose import projected
        stream=projected(tag)
        assert len(stream)==26176
    out={}
    for w,n in zip(a.V,(25723,26176)):
        rows=a.lay.overlay(w,a.lay.layout(w),stream[:n],a.lay.sections())
        B,D,_,loss=a.blind(rows)
        a.audit(rows,B,D)
        valid,info=a.summarize(B,D)
        package=v.package(v.single(rows),D,(tag,w),v.single([x for x in rows if x.rule=='strict']),True)
        y=v.answers(rows,D)
        desc,_=g.assess(D,package,y,True)
        out[w]=dict(inventory=info,loss=loss,results=desc)
        print(w,info['counts'],desc['primary'])
    a.save(tag,out)
def main():
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):raise RuntimeError
    a.verify(a.load('lock'));a.verify(a.load('admission'))
    task=sys.argv[1]
    def start(name):(a.D/(name+'.start')).touch(exist_ok=False)
    if task=='batch':
        for j in range(*map(int,sys.argv[2:])):
            assert 0<=j<20
            start(f'sim{j:02}')
            controls(j)
    elif task=='calibration':
        z=calibration();a.save(task,z);print(z)
    elif task in ('single','order'):
        start(task);native(task)
    elif task in ('Latin','Gothic','Farmer'):
        start(task);external(task)
    elif task=='power':
        out={}
        for w in a.V:
            B,E,_=a.decode(w)
            ix=v.lookup(B)
            out[w]=power([d for d in E if v.source(B,ix,d.fold,d.pair)])
        a.save('power',out)
    else:raise ValueError
if __name__=='__main__':main()
