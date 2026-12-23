"""Immutable per-fold predictions first. Answers applied only in the readback."""
import sys,json,gzip,hashlib,time,random,math,statistics
from fractions import Fraction
from collections import defaultdict,Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unseen_walk as walk,unseen_frame as frame,unseen_check as checks
from unseen_frame import P,encode,need

def atomic(p,d):
    b=gzip.compress(encode(d),compresslevel=2,mtime=0)
    tmp=p.with_suffix('.part')
    need(not p.exists())
    tmp.write_bytes(b)
    need(tmp.read_bytes()==b)
    tmp.rename(p)
def read(p):return json.loads(gzip.decompress(p.read_bytes()))
def ident(k):
    return tuple(tuple(x) for x in k)
def process(case,w,arm,rows,elig,folder):
    inventory={ident(t[0]):t[1:] for t in elig['positions']}
    seen=set()
    for fold in range(5):
        C,meta,offered,stats=frame.admit(rows,arm,fold)
        positions=[e for e,q,t in offered]
        questions=[q for e,q,t in offered]
        for (i,j),(names,gaps),_ in offered:
            h,k,split,weight,tags=inventory[i,j]
            assert h==meta[i].sheet and k==fold and split==meta[i].split and not (i,j) in seen
            assert tags==[[c[0] for c in g] for g in gaps]
            seen.add((i,j))
        name=folder/f'{w}-{arm}-{fold}.gz'
        seed=f'unseen/{case}/{w}/{arm}/{fold}'
        bind=hashlib.sha256(encode([seed,positions,questions])).hexdigest()
        if not name.exists():
            pred,movement=walk.predict(C,questions,seed)
            atomic(name,dict(binding=bind,pred=pred,movement=movement))
        record=read(name)
        assert record['binding']==bind and len(record['pred'])==len(offered)
        # No answer enters walk.predict.
        answers=[t for e,q,t in offered]
        ai=checks.audit(rows,fold,arm,C,questions,answers,positions,record['pred'])
        sub=defaultdict(list)
        for e in positions:sub[inventory[e][0]].append(e)
        for es in sub.values():
            weights=[Fraction(1,max(ai[i],ai[j])) for i,j in es]
            den=sum(weights)
            for e,t in zip(es,weights):assert Fraction(inventory[e][3])==t/den
        path=folder/f'{w}-{arm}-{fold}-labels.gz'
        labels=dict(sha=hashlib.sha256(name.read_bytes()).hexdigest(),indices=positions,answers=answers)
        if not path.exists():atomic(path,labels)
        assert encode(read(path))==encode(labels)
        print(w,arm,fold,len(questions),'verified',round(time.monotonic()-started,1),flush=True)
    assert seen==inventory.keys()
def records(folder,w,arm,elig):
    inventory={ident(t[0]):t[1:] for t in elig['positions']}
    records=[]
    movement=[]
    for fold in range(5):
        path=folder/f'{w}-{arm}-{fold}.gz'
        s=read(path);d=read(folder/f'{w}-{arm}-{fold}-labels.gz')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==d['sha']
        movement.append(s['movement'])
        for pos,a,p in zip(d['indices'],d['answers'],s['pred'],strict=True):
            key=ident(pos)
            h,k,label,wt,tags=inventory[key]
            assert k==fold and len(p['log_odds'])==41
            records.append((key,h,label,float(Fraction(wt)),a,p))
    assert len(records)==len(inventory)==len({r[0] for r in records})
    return records,movement
def row(t):
    key,h,label,weight,a,p=t
    logs=[x if a else -x for x in p['log_odds']]
    values=list(map(walk.logp,logs))
    return [walk.accuracy(logs[0]),float(abs(logs[0])<=1e-12),1+values[0],values[0]-values[1],
            walk.accuracy(logs[1]),p['zero']/p['cells'],p['shape_zero']/p['cells'],
            2**walk.logp(abs(logs[0])),float(p['zero']==p['cells']),*[values[0]-x for x in values[2:]]]
fields='accuracy tie equal pooled shape_accuracy zero shape_zero confidence no_path'.split()
def metric(v):
    return dict(zip(fields,v),gains=v[len(fields):],beats=sum(t>1e-12 for t in v[len(fields):]))
def avg(data):
    den=math.fsum(w for w,t in data)
    return [math.fsum(w*x for (w,t),x in zip(data,z))/den for z in zip(*(v for w,v in data))]
def summarize(records,movement,common,seed):
    buckets=defaultdict(lambda:defaultdict(list))
    tot=Counter()
    for t in records:
        k,h,l,w,a,p=t
        r=row(t)
        cal='low' if r[7]<.6 else 'mid' if r[7]<.75 else 'high'
        for tag in ['all',l,cal,'scarce' if min(p['degree'])<=2 else 'common_clues',
                    *(['common_positions'] if k in common else [])]:
            # Use original question weights, renormalizing among included questions within sheet.
            buckets[tag][h].append((w,r))
            tot[tag]+=1
    sheet={k:{h:avg(v) for h,v in b.items()} for k,b in buckets.items()}
    main=sheet['all']
    hs=sorted(main)
    def mean(hs,d=main):return metric(avg([(1,d[h]) for h in hs]))
    out={k:dict(n=tot[k],sheets=len(b),**mean(sorted(b),b)) for k,b in sheet.items()}
    omit={h:mean([x for x in hs if x!=h]) for h in hs}
    q=lambda x:x.split('-')[0]
    qset=sorted(set(map(q,hs)))
    loo={z:mean([x for x in hs if q(x)!=z]) for z in qset}
    qmean={z:mean([x for x in hs if q(x)==z]) for z in qset}
    rng=random.Random(seed+'/bootstrap')
    bs=[mean(rng.choices(hs,k=len(hs))) for _ in range(2000)]
    ranges={k:[sorted(x[k] for x in bs)[i] for i in [49,1949]] for k in ('accuracy','equal','pooled')}
    o=out['all']
    flags=dict(acc=o['accuracy']>=.55,equal=o['equal']>=.01,pooled=o['pooled']>=.01,
               drops=all(min(x['equal'],x['pooled'])>0 for x in omit.values()),disrupt=o['beats']>=38,
               changed=all(sum(m['changed'])>0 for m in movement))
    def extremes(i):return min(row(t)[i] for t in records)
    return dict(summary=out,sheet={h:metric(v) for h,v in main.items()},gathering=qmean,
           delete_sheet=omit,delete_gathering=loo,flags=flags,bootstrap=ranges,movement=movement,
           min_gain=[extremes(2),extremes(3)],raw_ties=sum(row(t)[1] for t in records),
           zero_cells=[sum(t[5][f] for t in records) for f in ['zero','cells']])
def execute(case,mode):
    frame.verify('freeze.json')
    frame.verify('admission.json')
    native=case=='native'
    folder=P/case
    if mode=='once':folder.mkdir()
    need(folder.is_dir() and not (folder/'audit.json').exists())
    data=frame.native() if native else frame.readable(case)
    arms=['local','strict'] if native else ['local']
    if native:
        path=P/'support.json'
        census=json.loads(path.read_bytes())
        # Frozen eligible question keys and masks checked on each slot by process.
        for w in data:
            frame.validated(data[w],*frame.src.source.scope())
    else:
        path=folder/'support.json'
        census=frame.census(data,arms)
        if not path.exists():frame.save(f'{case}/support.json',census)
        need(encode(census)==path.read_bytes())
    for arm in arms:
        common=set.intersection(*({ident(t[0]) for t in census[arm][w]['positions']} for w in data))
        for w in data:
            e=census[arm][w]
            if not e['ok']:
                print('counts only',case,w,arm,e['summary']['questions'])
                continue
            end=folder/f'{w}-{arm}.json'
            if end.exists():continue
            process(case,w,arm,data[w],e,folder)
            r,m=records(folder,w,arm,e)
            result=summarize(r,m,common,f'unseen/{case}/{w}/{arm}')
            frame.save(f'{case}/{end.name}',result)
    from unseen_verify import audit
    audit(case)
if __name__=='__main__':
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.argv[1] in ['native','Latin','Gothic']
         and sys.argv[2:] in [['once'],['resume']])
    started=time.monotonic()
    execute(*sys.argv[1:])
