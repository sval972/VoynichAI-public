"""Probe midpoint recurrence controls under an invertible archived unit grouping."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1936 as bridge

half, near = bridge.half, bridge.near
base, page, encode = bridge.base, bridge.page, bridge.encode
markers, partition = bridge.markers, bridge.partition
SOURCE = bridge.SOURCE
OUT = "results/E1941"
REG = "data/metadata/E1941_registration.json"
PROTOCOL = "experiments/E1941_MIDPOINT_UNIT_SENSITIVITY_PROTOCOL.md"
CODE = "tools/E1941.py"
ORIENTATIONS, VIEWS, MODELS, ENDPOINTS = bridge.ORIENTATIONS,bridge.VIEWS,bridge.MODELS,bridge.ENDPOINTS
REPRESENTATIONS = ("TYPED","GROUPED")


def relation(pairs,audit):
    types=set(pairs)
    counts=[]
    for i in (0,1):
        if audit:
            by_type = sorted(types,key=lambda r:r[i])
            degree = Counter(sum(1 for _ in g) for _,g in groupby(by_type,key=lambda r:r[i]))
        else:
            refs=defaultdict(set)
            for pair in types:
                refs[pair[i]].add(pair[1-i])
            degree=Counter(len(z) for z in refs.values())
        counts.append((degree.total(),sum(n for d,n in degree.items() if d>1)))
    return dict(links=len(types),typed_types=counts[0][0],grouped_types=counts[1][0],
                typed_conflicts=counts[0][1],grouped_conflicts=counts[1][1],
                passes=counts[0][1]==counts[1][1]==0)


def rep_frames(src,audit):
    observations=[(word,tuple(seq)) for r in src.values()
                  for word,seq in zip(r["tokens"],r["units"],strict=True)]
    check=relation(observations,audit)
    units=sorted({a for _,s in observations for a in s})
    assert len(units)<=6400
    symbols={q:chr(0xe000+i) for i,q in enumerate(units)}
    check.update(tokens=len(observations),n_units=len(units),mapping_sha=sha256(encode(symbols)).hexdigest(),
                 width_changes=sum(len(w)!=len(a) for w,a in observations),
                 shortened=sum(len(w)>len(a) for w,a in observations))
    frame={m:defaultdict(lambda:defaultdict(list)) for m in REPRESENTATIONS}
    if not check["passes"]:
        return check,None
    for l,r in sorted(src.items()):
        a,b=r["group"],r["page"]
        t=r["tokens"]
        g=["".join(symbols[z] for z in u) for u in r["units"]]
        assert len(t)==len(g)
        for m,w in zip(REPRESENTATIONS,(t,g),strict=True):
            frame[m][a][b].extend(half.span(l,w))
    return check,frame


def support(frames):
    answer={}
    for side in ORIENTATIONS:
        z={g:[bridge.support(x,side)[1] for x in pages.values()] for g,pages in frames.items()}
        n=sum(sum(p) for p in z.values())
        m=sum(any(p) for p in z.values())
        answer[side]=dict(slots=n,groups=m,passes=n>=200 and m>=25)
    return answer


def interval(d,seed,audit,margin):
    s=partition.effects.effect({g:float(x) for g,x in d.items()},seed,audit)[0]
    q=(s["mean"],*s["deletion"],*s["range"])
    return s | dict(
        excess=min(s["mean"],s["deletion"][0])>margin and s["range"][0]>0,
        equivalent=max(map(abs,q))<margin)


def compare(panels,seed,audit):
    panels_out={}
    gains={}
    for i,end in enumerate(ENDPOINTS):
        margin=bridge.MARGINS[end]
        n={g:sum(v["opportunity"][i] for v in pages.values()) for g,pages in panels.items()}
        actual={g:Fraction(1000*sum(v["observed"][i] for v in panels[g].values()),x)
                for g,x in n.items() if x}
        outputs={}
        for si,orientation in enumerate(ORIENTATIONS):
            outputs[orientation]={}
            residuals={}
            for m,model in enumerate(MODELS):
                means={g:1000*sum(Fraction(*v["predictions"][orientation][model][i])
                          for v in panels[g].values())/n[g] for g in actual}
                diffs={g:actual[g]-means[g] for g in means}
                residuals[model]=diffs
                outputs[orientation][model]=interval(diffs,seed+10*i+2*m+si,audit,margin) | dict(
                    observed=float(sum(actual.values())/len(actual)),
                    expected=float(sum(means.values())/len(means)),groups=len(actual))
            if end=="EXACT":
                gains[orientation]={g:abs(residuals["STOCK"][g])-abs(residuals["BRIDGE_COUNTS"][g]) for g in actual}
        panels_out[end]=outputs
    return panels_out,gains


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,whole={},{}
    for view in VIEWS:
        src=entries[view]
        check,frame=rep_frames(src,audit)
        views[view]=dict(identity=check,lines=len(src),groups=len({r["group"] for r in src.values()}))
        if frame is not None:
            views[view]["support"]={m:support(f) for m,f in frame.items()}
            whole[view]=frame
        checkpoint(dict(view=view,stage="REPRESENTATION_BINDING",identity=check))
    tag="MIDPOINT_UNIT_SENSITIVITY_"
    if not all(s["identity"]["passes"] for s in views.values()):
        return dict(outcome=tag+"UNASSESSABLE_WORD_IDENTITY",views=views,source_policy_counts=policy)
    if not all(k["passes"] for v in views.values() for s in v["support"].values() for k in s.values()):
        return dict(outcome=tag+"UNASSESSABLE_MOBILITY",views=views,source_policy_counts=policy)

    complete={m:[] for m in REPRESENTATIONS}
    simple_equiv=[]
    for i,(view,frame) in enumerate(whole.items()):
        scores={}
        gain={}
        for m,p in frame.items():
            ledger={}
            for g,pages in p.items():
                budget()
                ledger[g]={v:bridge.evaluate_page(rows,audit) for v,rows in sorted(pages.items())}
                checkpoint(dict(view=view,stage="MIDPOINT_UNIT_MOMENTS",representation=m,group=g,pages=len(pages)))
            seed=(1936000 if m=="TYPED" else 1941000)+100*i
            comp,change=compare(ledger,seed,audit)
            scores[m]=dict(ledger=ledger,comparison=comp)
            gain[m]=change
            for z in comp["EXACT"].values():
                complete[m].append(z["STOCK"]["excess"] and z["BRIDGE_COUNTS"]["equivalent"])
                if m=="GROUPED":
                    simple_equiv.append(z["STOCK"]["equivalent"])
        a,b=(scores[k]["ledger"] for k in REPRESENTATIONS)
        assert a.keys()==b.keys()
        for g,ps in a.items():
            assert ps.keys()==b[g].keys()
            for p,v in ps.items():
                u=b[g][p]
                assert v["opportunity"][0]==u["opportunity"][0] and v["observed"][0]==u["observed"][0]
        contrast={}
        for j,r in enumerate(ORIENTATIONS):
            a,b=(gain[m][r] for m in REPRESENTATIONS)
            assert a.keys()==b.keys()
            contrast[r]=interval({g:b[g]-a[g] for g in a},1941500+100*i+j,audit,1)
        views[view].update(scores=scores,paired_gain_change=contrast)
    typed,grouped=(all(complete[m]) for m in REPRESENTATIONS)
    outcome="REPRESENTATION_ROBUST" if typed and grouped else (
        "UNIT_SENSITIVE" if typed and all(simple_equiv) else "OPEN")
    return dict(outcome=tag+outcome,views=views,source_policy_counts=policy)


def qualify():
    a=[("che",("Z9","A1")),("ae",("A2","A1")),("ae",("A2","A1"))]
    assert relation(a,False)==relation(a,True)
    assert relation(a,False)["passes"]
    b=a+[("che",("Z9","A2")),("ba",("A2","A1"))]
    check=relation(b,True)
    assert check==relation(b,False)
    assert check["typed_conflicts"]==1 and check["grouped_conflicts"]==1 and not check["passes"]
    assert len("che")!=len("ae") and len(a[0][1])==len(a[1][1])
    assert sum(x!=y for x,y in zip(a[0][1],a[1][1],strict=True))==1


def fixture():
    alphabet=half.half.transitions.ALPHABET
    e_code="A"+"123456789abcdefghijklmnopq"[alphabet.index("e")]
    for row,split,folds in bridge.fixture():
        words=row["tokens"]+["che"]
        units=row["units"]+[["Z9",e_code]]
        spans=row["spans"]+[[dict(start=0,end=2,code="Z9",rule_line=1),
                            dict(start=2,end=3,code=e_code,rule_line=1)]]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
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
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(t['passes'] for v in result['views'].values() for s in v['support'].values() for t in s.values())
        assert all(v['identity']['width_changes']>0 for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact identity bijection and conflicting mapping refusal','different declared edit units',
                'invariant exact pair targets','both full-size invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
