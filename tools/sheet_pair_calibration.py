"""One exploratory calibration. No manuscript content, parameter search or adaptive jobs."""
from pathlib import Path
import sys,time,json,math,itertools,subprocess,os
from concurrent.futures import ThreadPoolExecutor
from statistics import NormalDist
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_layouts as l
import sheet_pair_external_case as external
import sheet_pair_recipes as cookbook

need=l.need
ROOT=l.OUT/'calibration'
READINGS=('IT','ZL')
SEEDS={mode:[24121000+100*j+i for i in range(20)] for j,mode in enumerate(('repeat','link'))}
CONTROL=['Latin','Gothic','Farmer']
SCALE=['Latin-'+w+'-plain' for w in READINGS]
OTHER=[t+'-'+w+'-'+a for t in CONTROL for w in READINGS for a in external.VIEWS
       if not(t=='Latin' and a=='plain')]
SYNTH=[f'{t}-{w}-{i}' for i in range(20) for t in SEEDS for w in READINGS]


def verify(k,r):
    need(r['key']==k and r['layout_pin']==l.PIN)
    w=k.split('-')[1]
    s=r['model']['all']
    need(s['n']=={'IT':19502,'ZL':7640}[w] and s['sheets']=={'IT':46,'ZL':45}[w])
    need(math.isclose(s['added']-s['base'],s['gain'],abs_tol=1.e-11))
    need(math.isclose(s['added']-s['disrupted'],s['net'],abs_tol=1.e-11))
    need(len(r['shifts'])==5 and sum(n for n,m,c in r['shifts'])==4*s['n'])
    need(all(0<=c<=m<=n for n,m,c in r['shifts']))
    return r


def load(k):
    return verify(k,json.loads((ROOT/(k+'.json')).read_bytes()))


def save(k,r):
    dest=ROOT/(k+'.json')
    raw=(json.dumps(r,allow_nan=False,sort_keys=True)+'\n').encode()
    with dest.with_suffix('.part').open('xb') as f:
        f.write(raw)
    need(not dest.exists())
    dest.with_suffix('.part').rename(dest)


def scale_pass(r):
    s=r['model']
    return min(s['all']['gain'],s['all']['net'],s['outside_recent']['gain'])>0 and all(
        changed>0 for n,m,changed in r['shifts'])


def positive(r,b):
    if b is None:
        return None
    v=r['model']['all']
    return scale_pass(r) and v['gain']>=b and v['drop_one'][0]>0


def reference():
    rr=list(map(load,SCALE))
    ok=all(map(scale_pass,rr))
    return dict(calibrated=ok,benchmark=.5*min(r['model']['all']['gain'] for r in rr) if ok else None)


def benchmark():
    record=json.loads((ROOT/'benchmark.json').read_bytes())
    need(record==reference())
    return record['benchmark']


def case(k):
    need(k in SCALE+OTHER+SYNTH)
    if k not in SCALE:
        benchmark()
    t,w,a=k.split('-')
    d=l.layout(w)
    n=sum(x['slots'] for x,h in d)
    sec=l.sections()
    if t in CONTROL:
        if t=='Farmer':
            books=cookbook.source()
            seq=[x for i,words in books for x in words]
            need((len(books),len(seq))==(688,32536))
        else:
            seq=external.projected(t)
        need(len(seq)>=26176 and set(''.join(seq[:n]))<=set(external.ALPHABET))
        result=external.assess(d,w,sec,seq[:n],a)
    else:
        seed=SEEDS[t][int(a)]
        rows=l.overlay(w,d,l.invented(n,t,seed),sec)
        table=l.report(rows,'strict')
        result=dict(model=table['support'],shifts=[table['fit'][i]['training_shifts'] for i in range(5)],
                    seed=seed,layout_pin=l.PIN)
    result.update(key=k)
    save(k,verify(k,result))


def batch(mode):
    ROOT.mkdir(exist_ok=True)
    if mode=='scale':
        tasks=SCALE
    else:
        benchmark()
        tasks=OTHER if mode=='external' else SYNTH
    def worker(k):
        dest=ROOT/(k+'.json')
        if dest.is_file():
            load(k)
            return
        if (ROOT/'pause').exists():
            return
        now=time.monotonic()
        try:
            subprocess.run([sys.executable,'-I','-B','-S',str(Path(__file__).resolve()),'one',k],
                           check=True,timeout=480)
            load(k)
        except Exception:
            (ROOT/'pause').touch()
            raise
        print(k,round(time.monotonic()-now,1),'s checked',flush=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(worker,tasks))
    if mode=='scale' and not (ROOT/'pause').exists():
        ref=reference()
        if not (ROOT/'benchmark.json').exists():
            save('benchmark',ref)
        print('Latin',benchmark())


def interval(k,n):
    z=NormalDist().inv_cdf(.975)
    p=k/n
    middle=p+z*z/(2*n)
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return [max(0,(middle-half)/(1+z*z/n)),min(1,(middle+half)/(1+z*z/n))]


def diagnostics():
    b=benchmark()
    print('benchmark',b)
    for k in SCALE+OTHER:
        q=load(k)
        v=q['model']['all']
        print(k,positive(q,b),*(round(x,6) for x in (v['gain'],v['net'],q['model']['outside_recent']['gain'],
              *v['drop_one'],*v['fixed_fit_range'])),[sum(i) for i in zip(*q['shifts'])])
    for t in SEEDS:
        votes={w:[load(f'{t}-{w}-{i}') for i in range(20)] for w in READINGS}
        for w in READINGS:
            gains=[q['model']['all']['gain'] for q in votes[w]]
            print(t,w,'mean/min/max',sum(gains)/20,min(gains),max(gains))
        if b is not None:
            for names in [('IT',),('ZL',),READINGS]:
                k=sum(all(positive(votes[w][i],b) for w in names) for i in range(20))
                print(t,names,k,interval(k,20))


def check():
    seeds=list(itertools.chain.from_iterable(SEEDS.values()))
    assert len(set(seeds))==40 and 24120001 not in seeds
    assert len(set(SCALE+OTHER+SYNTH))==98
    v=dict(all=dict(gain=.2,net=.15,drop_one=(.05,.3)),outside_recent={'gain':.08})
    q=dict(model=v,shifts=[[10,8,6]]*5)
    assert positive(q,.2) and not positive(q,.201) and positive(q,None) is None
    assert not scale_pass(dict(q,shifts=[[10,0,0]]))
    for k in ['gain','net','drop_one']:
        h=v['all'].copy()
        h[k]=(0,.4) if k=='drop_one' else 0
        assert not positive(dict(q,model=dict(v,all=h)),.1)
    assert not scale_pass(dict(q,model=dict(v,outside_recent={'gain':0})))
    assert .16<interval(0,20)[1]<.17 and .83<interval(20,20)[0]<.84
    print('threshold, failure, omission, seed and interval fixtures passed')


if __name__=='__main__':
    if not __debug__ or not sys.flags.isolated or not sys.flags.no_site:
        raise SystemExit(2)
    if len(sys.argv)==3 and sys.argv[1]=='one':
        case(sys.argv[2])
    elif sys.argv[1:] in (['scale'],['external'],['synthetic']):
        batch(sys.argv[1])
    elif sys.argv[1:]==['report']:
        diagnostics()
    elif sys.argv[1:]==['check']:
        check()
    else:
        raise SystemExit(2)
