"""Fixed exploratory E2413 case runner. No selectable input paths."""
import hashlib,sys,time,subprocess,json,os,math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter,defaultdict
from itertools import product
from random import Random
from statistics import fmean
sys.path.insert(0,str(Path(__file__).resolve().parent))
import remote_mixture as model, remote_opportunity as intake, remote_audit as other
import sheet_pair_layouts as l, sheet_pair_external_case as external, sheet_pair_recipes as recipe
from sheet_pair_model import ABC
need=l.need
HERE=Path(__file__).resolve()
OUT=intake.OUT
LOCK=HERE.parent.parent/'experiments/E2413_LOCK.json'
READ=('IT','ZL')
ARMS=('topic','shuffle','copy')
WORK=('Latin','Gothic','Farmer')
SYN=[f'{a}-{w}-{i}' for i in range(10) for a,w in product(ARMS,READ)]
EXT=[f'{a}-{w}' for a,w in product(WORK,READ)]
DEV=['development-'+w for w in READ]
ORD={'IT':17427,'ZL':6344}

def pins():
    pins=json.loads(LOCK.read_bytes())
    for name,digest in pins.items():
        need(hashlib.sha256((l.ROOT/name).read_bytes()).hexdigest()==digest)
    return hashlib.sha256(LOCK.read_bytes()).hexdigest()

def generated(design,index):
    # Common topics across views. Fitting and assessment do not see the topic IDs.
    need(0<=index<10)
    topics={}
    ab='abcdefghijklmnop'
    bank=[['a'+u+v+u+v+'z' for v in ab] for u in ab[:8]]
    s=str(24130000+index)
    seq=[]
    strata=defaultdict(list)
    for x,_ in design:
        p=x['side']
        if p not in topics:
            topics[p]=Random(s+'/topic/'+p).randrange(8)
        rng=Random(s+'/site/'+x['address'])
        for i in range(x['slots']):
            strata[x['fold'],x['rule']=='strict'].append(len(seq))
            seq.append(rng.choice(bank[topics[p]]))
    shuffled=seq.copy()
    for k,ix in strata.items():
        y=[seq[i] for i in ix]
        Random(s+'/shuffle/'+repr(k)).shuffle(y)
        for j,t in zip(ix,y):
            shuffled[j]=t
    # Draw from exactly this same bag without replacement. Preserve fold and admission.
    copied=[]
    stock={k:Counter(shuffled[j] for j in ix) for k,ix in strata.items()}
    rng=Random(s+'/copy')
    for x,_ in design:
        bag=stock[x['fold'],x['rule']=='strict']
        run=[]
        for i in range(x['slots']):
            recent=[w for w in run[-8:] if bag[w]]
            if recent and rng.randrange(6)==0:
                t=rng.choice(recent)
            else:
                t=rng.choices(list(bag),weights=list(bag.values()))[0]
            copied.append(t)
            bag[t]-=1
            run.append(t)
    assert len(copied)==len(shuffled)==len(seq) and not any(any(v.values()) for v in stock.values())
    for k,ix in strata.items():
        assert Counter(seq[i] for i in ix)==Counter(copied[i] for i in ix)==Counter(shuffled[i] for i in ix)
    return dict(topic=seq,shuffle=shuffled,copy=copied)

def prepare(k):
    tag,w,*seed=k.split('-')
    if tag=='development':
        bank=intake.native()
        need(intake.count(bank)==json.loads((OUT/'inventory.json').read_bytes()))
        return [x for x in bank if x.w==w],ABC
    d=l.layout(w)
    n=sum(x['slots'] for x,h in d)
    section=l.sections()
    if tag in ARMS:
        seq=generated(d,int(seed[0]))[tag]
        abc=ABC
    else:
        abc=external.ALPHABET
        if tag=='Farmer':
            b=recipe.source()
            words=[v for _,line in b for v in line]
            need(len(b)==688 and len(words)==32536)
        else:
            words=external.projected(tag)
            need(len(words)==26176)
        seq=words[:n]
    need(n in (25723,26176) and len(seq)==n and set(''.join(seq))<=set(abc))
    return l.overlay(w,d,seq,section),abc

def summarize(r):
    summary={}
    for label,rows in r['bins'].items():
        summary[label]=dict(n=sum(v['n'] for v in rows.values()),sheets=len(rows))
        for key in ('base','added','disrupted','gain','net'):
            summary[label][key]=fmean(v[key]/v['n'] for v in rows.values())
    means={s:v['gain']/v['n'] for s,v in sorted(r['bins']['all'].items())}
    drop={s:fmean(v for t,v in means.items() if t!=s) for s in means}
    rng=Random('sheet-resampling-v1')
    boot=sorted(fmean(rng.choices(list(means.values()),k=len(means))) for _ in range(4000))
    screen=summary['all']['gain']>=.01 and summary['all']['net']>0 and min(drop.values())>0 and summary.get('distant',{}).get('gain',0)>0
    r.update(summary=summary,interval=[boot[100],boot[-101]],drop=drop,screen=screen)
    return r

def load(k,pin,check=True):
    value=json.loads((OUT/(k+'.json')).read_bytes())
    need(value['key']==k and value['pin']==pin)
    if check:
        other.audit(value,ORD[k.split('-')[1]],45)
    return value

def process(k,pin):
    need(k in SYN+EXT+DEV and not (OUT/(k+'.json')).exists())
    t=time.process_time()
    rows,abc=prepare(k)
    v=summarize(model.aggregate(rows,abc))
    v.update(pin=pin,key=k,cpu=time.process_time()-t)
    other.audit(v,ORD[k.split('-')[1]],45)
    intake.write(OUT/(k+'.json'),v)

def batch(tasks,pin):
    def run(k):
        if (OUT/'pause').exists():
            return
        if (OUT/(k+'.json')).is_file():
            load(k,pin)
            return
        try:
            need(not (OUT/(k+'.part')).exists())
            with (OUT/(k+'.start')).open('xb') as f:
                f.write((pin+'\n').encode())
            subprocess.run([sys.executable,'-I','-B',str(HERE),'one',k],timeout=480,check=True)
            done=load(k,pin)
            print('audited',k,round(done['cpu'],2),flush=True)
        except BaseException:
            (OUT/'pause').touch()
            raise
    with ThreadPoolExecutor(max_workers=4 if tasks!=DEV else 1) as pool:
        list(pool.map(run,tasks))
    need(not (OUT/'pause').exists())

def check():
    from check_sheet_pair_model import fixture
    rows=list(fixture())
    d=[(dict(side=r.page,slots=8,rule=r.rule,address=r.loc,fold=r.fold),None) for r in rows]
    x=generated(d,0)
    assert x==generated(d,0) and len(set(map(tuple,x.values())))==3
    types=sorted(set(x['topic']))
    assert all(model.m.edge(a)==model.m.edge(b) and not model.m.one(a,b) for a,b in product(types,repeat=2))
    v=summarize(model.aggregate(rows,'ab'))
    other.audit(v,70,5)
    v['drop'][min(v['drop'])]+=1
    try:
        other.audit(v,70,5)
    except AssertionError:
        print('synthetic marginals, toy delivery and corrupt omission detection passed')
        return
    raise AssertionError

if __name__=='__main__':
    if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode or len(sys.argv)<2:
        raise SystemExit(2)
    command=sys.argv[1:]
    if command==['check']:
        check()
    else:
        pin=pins()
        need(not (OUT/'pause').exists())
        if command==['controls']:
            batch(SYN+EXT,pin)
        elif command==['development']:
            for k in SYN+EXT:
                load(k,pin)
            batch(DEV,pin)
        elif len(command)==2 and command[0]=='one':
            k=command[1]
            need(k in SYN+EXT+DEV and (OUT/(k+'.start')).read_bytes()==(pin+'\n').encode())
            process(k,pin)
        else:
            raise SystemExit(2)
