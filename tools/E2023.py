"""Predict the linked line-start slot from two different spelling projections."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1930 as linked, E1938 as inference, E2010 as units

base,page,encode=linked.base,linked.page,linked.encode
markers,context=linked.markers,linked.context
SOURCE,LINKS=linked.SOURCE,linked.LINKS
VIEWS=("ZL_EVA","IT_EVA")
MAPS=("TYPED","CANONICAL")
REG="data/metadata/E2023_registration.json"
PROTOCOL="experiments/E2023_LINKED_ONSET_REMAINDER_PROTOCOL.md"
CODE="tools/E2023.py"
OUT="results/E2023"
REGIONS=("PREFIX","REMAINDER")
MASS=20
MARGIN=.02


def matched_indices(typed,canonical):
    widths=list(zip(map(len,typed),map(len,canonical),strict=True))
    if min(widths[0])<3:
        return None,widths[0]
    rest=[i for i,w in enumerate(widths[1:-1],1) if w==widths[0]]
    return ([0,*rest] if rest else None),widths[0]


def population(src,pairs):
    left,right={},{}
    for r in src.values():
        units.remember(zip(r["tokens"],r["units"],strict=True),left,right)
    retained={}
    dispositions=Counter()
    for prev,loc in sorted(pairs):
        r=src[loc]
        typed=[tuple(w) for w in r["tokens"]]
        canon=[tuple(u) for u in r["units"]]
        chosen,width=matched_indices(typed,canon)
        if chosen is None:
            dispositions["SHORT" if min(width)<3 else "NO_MATCHED_BODY"]+=1
            continue
        forms={}
        for label,render in zip(MAPS,(typed,canon),strict=True):
            forms[label]={r:tuple(render[i][:2] if r=="PREFIX" else render[i][2:] for i in chosen)
                          for r in REGIONS}
        eid=sha256(encode([prev,loc,width,chosen])).hexdigest()
        retained[loc]=dict(group=r["group"],fold=r["fold"],predecessor=prev,width=width,
                            original_count=len(typed),indexes=chosen,identity=eid,forms=forms)
        dispositions["ELIGIBLE"]+=1
    assert sum(dispositions.values())==len(pairs)
    return retained,dict(dispositions)


def fit_roles(rows,label,region):
    book=defaultdict(lambda:[Counter(),Counter()])
    for r in rows:
        first,*body=r["forms"][label][region]
        a,b=book[r["width"]]
        a[first]+=1
        b.update(body)
    return book


def odds(counts,z,audit):
    a,b=counts
    pool=a+b
    k=pool.total()+len(pool)+1
    prior=pool[z]+1
    if audit:
        p=[(c[z]+MASS*F(prior,k))/(c.total()+MASS) for c in (a,b)]
        return p[0]/p[1]
    return F(a[z]*k+MASS*prior,b[z]*k+MASS*prior)


def predict(counts,forms,audit):
    options=[odds(counts,z,audit) for z in forms]
    top=options[0]
    if audit:
        return [1/(1+w/top) for w in options[1:]]
    return [top/(top+w) for w in options[1:]]


def metrics(view,roster,audit,budget,checkpoint):
    labels={m:{a:{} for a in REGIONS} for m in MAPS}
    fit_geometry={}
    for fold in sorted({r["fold"] for r in roster.values()}):
        fit=[r for r in roster.values() if r["fold"]!=fold]
        query={l:r for l,r in roster.items() if r["fold"]==fold}
        assert not ({r["group"] for r in fit}&{r["group"] for r in query.values()})
        fit_geometry[str(fold)]=dict(lines=len(fit),target=len(query))
        for label in MAPS:
            for part in REGIONS:
                book=fit_roles(fit,label,part)
                for loc,r in query.items():
                    forms=r["forms"][label][part]
                    counts=book.get(r["width"],[Counter(),Counter()])
                    p=predict(counts,forms,audit)
                    assert len(p)==len(r["indexes"])-1 and all(0<x<1 for x in p)
                    labels[label][part][loc]=dict(probs=list(map(str,p)),
                        unseen=sum(z not in counts[0] and z not in counts[1] for z in forms),
                        borrowed_width=r["width"] not in book)
        checkpoint(dict(view=view,stage="HELD_SPELLING_ODDS",fold=fold,**fit_geometry[str(fold)]))
        budget()
    return labels,fit_geometry


def scores(rows,roster,seed,audit):
    by_group=defaultdict(list)
    for l,r in rows.items():
        gains=[log2(float(2*F(s))) for s in r["probs"]]
        assert gains
        by_group[roster[l]["group"]].append(fsum(gains)/len(gains))
    return inference.interval({g:fsum(z)/len(z) for g,z in by_group.items()},seed,audit,MARGIN)


def evaluate(raw,links,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for i,v in enumerate(VIEWS):
        src=entries[v]
        pairs=context.link_rows(src,links[v],owned,v)
        roster,dispositions=population(src,pairs)
        kinds=dict(links=len(pairs),starts=len(roster),groups=len({r["group"] for r in roster.values()}),
                   matched_pairs=sum(len(r["indexes"])-1 for r in roster.values()))
        kinds["passes"]=kinds["starts"]>=100 and kinds["groups"]>=20
        saved={l:{k:z for k,z in r.items() if k!="forms"} for l,r in roster.items()}
        out=views[v]=dict(support=kinds,dispositions=dispositions,roster=saved,decision="UNASSESSABLE")
        if not kinds["passes"]:
            continue
        labels,fits=metrics(v,roster,audit,budget,checkpoint)
        stat={m:{r:scores(labels[m][r],roster,2023000+100*i+2*k+j,audit)
                 for j,r in enumerate(REGIONS)} for k,m in enumerate(MAPS)}
        decision="OPEN"
        if all(x["REMAINDER"]["positive"] for x in stat.values()):
            decision="REMAINDER_GAIN"
        elif all(x["PREFIX"]["positive"] and x["REMAINDER"]["equivalent"] for x in stat.values()):
            decision="PREFIX_ONLY_COMPATIBLE"
        out.update(statistics=stat,fit_coverage=fits,candidates=labels,decision=decision)
    return dict(outcome="/".join(views[v]["decision"] for v in VIEWS),views=views,
                protected_access=False,source_policy_counts=policy)


def qualify():
    a,b=Counter({("a",):4,("b",):2}),Counter({("a",):1,("c",):3})
    forms=[("a",),("b",),("c",),("d",),("a",)]
    p=predict((a,b),forms,False)
    assert p==predict((a,b),forms,True)
    assert p[-1]==F(1,2) and len(set(p))>2
    assert predict((Counter(),Counter()), forms,False)==[F(1,2)]*4
    assert matched_indices(["abc","def","ghi","jjj"],[(1,2,3),(4,5),(3,4,5),(1,1,1)])[0]==[0,2]
    assert matched_indices(["abc","ab","abc"],[(1,2),(4,5),(1,1)])[0] is None
    x,y=F(3,7),F(2,11)
    assert (2*x/(x+y))*(2*y/(x+y))<=1
    pair=[F(8,9),F(1,9)]
    assert sum(pair)==1 and pair[0]>F(1,2)


def fixture():
    codes=dict(zip("abcdefghijklmnopqrstuvwxyz","123456789abcdefghijklmnopq",strict=True))
    for row,split,folds in context.adjacent_fixture():
        n=len(row["tokens"])
        suffix="xyz" if row["source"]=="ZL" else "yyy"
        start_suffix="xyz" if row["source"]=="ZL" else "xxx"
        words=["aa"+start_suffix]+["bb"+suffix]*(n-1)
        canonical=[["A"+codes[c] for c in w] for w in words]
        spans=[[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(seq)] for seq in canonical]
        yield row|dict(tokens=words,units=canonical,spans=spans),split,folds

def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=180:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            names = ('E008_TRAIN_DERIVED',*LINKS)
            inputs = []
            for i,(name,(path,digest)) in enumerate(zip(names,sources.items(),strict=True)):
                budget()
                journal.write(encode(dict(path=path,sha256=digest,role=name)))
                journal.flush()
                consumed.append(path)
                inputs.append(markers.edits.read_archive(path,digest,True) if i==0 else context.metadata(path,digest))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            result = evaluate(inputs[0],dict(zip(LINKS,inputs[1:],strict=True)),split,folds,
                              audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        native = out+'/invented.jsonl.gz'
        geometry = {view:{} for view in LINKS}
        with gzip.open(ROOT/native,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
                if row['view'].endswith('|strict-v1'):
                    geometry[row['source']+'_EVA'][row['locus_id']] = row['folio_group']
        sources = {native:base.sha(native)}
        for view,lines in geometry.items():
            synthetic = []
            for loc,g in lines.items():
                p,n = loc.rsplit('.',1)
                next_id = p+'.'+str(int(n)+1)
                synthetic.append(dict(locus=loc,group=g,page=p,next_locus=next_id,eligible=next_id in lines))
            path = out+'/invented_'+view+'.json.gz'
            with gzip.open(ROOT/path,'xb') as stream:
                stream.write(encode(synthetic))
            sources[path] = base.sha(path)
        for audit in (False,True):
            receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v['support']['passes'] for v in result['views'].values())
        assert result['outcome']=='PREFIX_ONLY_COMPATIBLE/REMAINDER_GAIN'
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['held normalized odds and unseen fallback','paired exact width filters and fold isolation',
                'prefix-only and distributed planted alternatives','two full-size invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and reg['source_order']==list(SOURCE)
    assert not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
