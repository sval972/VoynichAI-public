"""Compare necessary edit activation after target and donor agreement."""

from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1964 as matched
from tools import E1972 as ref
from tools import E1974 as wide

base,page,encode,markers=ref.base,ref.page,ref.encode,ref.markers
half,parity,full=ref.half,ref.parity,ref.full
SOURCE,VIEWS=ref.SOURCE,matched.VIEWS
OUT="results/E1975"
REG="data/metadata/E1975_registration.json"
PROTOCOL="experiments/E1975_MATCHED_EDIT_ACTIVATION_PROTOCOL.md"
CODE="tools/E1975.py"
CONDITIONS=("FULL_DONORS","AGREEING_DONORS")
ZERO,ONE=Fraction(0),Fraction(1)
MARGIN=Fraction(3)
Q=ref.Q


def recognized(roles,profiles,graph):
    total=[ZERO,ZERO]
    same=[ZERO,ZERO]
    for (a,b),n in sorted(roles.items()):
        ranges=ref.pair_rates(profiles[a],profiles[b],graph)
        for i in range(2):
            count=n*sum(r[i] for r in ranges)
            total[i]+=count
            if a==b:
                same[i]+=count
    def enclosing(bounds):
        return [ref.outward_unit(bounds[0])[0],ref.outward_unit(bounds[1])[1]]
    return enclosing(total),enclosing(same)


def page_result(lines,fits,graphs,common,audit):
    archive=matched.page_result(lines,common,audit)
    if "parts" not in archive:
        return dict(anchor=archive)
    frames=[matched.describe(x,audit)[0] for x in lines]
    agreed={x for x in lines[0].keys()&lines[1].keys() if lines[0][x]==lines[1][x]}
    parts=[]
    for i,record in enumerate(archive["parts"]):
        snapshots=[[x for x in a[i] if x.line in agreed and x.word in common] for a in frames]
        assert snapshots[0]==snapshots[1]
        target=snapshots[0]
        assert sha256(encode([(x.line,x.index) for x in target])).hexdigest()==record["target_sha256"]
        roles=ref.hidden.role_pairs(target,audit)
        n=roles.total()
        g=sum(k for (a,b),k in roles.items() if a==b)
        assert n==record["denominator"]
        totals=[ref.observed_events(a,graph,audit) for a,graph in zip(snapshots,graphs,strict=True)]
        assert totals[0]==totals[1] and totals[0][0]==n
        events=totals[0][1]
        assert events[0]==record["same_word_pairs"]
        donors=[a[1-i] for a in frames]
        agree=[[x for x in a if x.line in agreed and x.word in common] for a in donors]
        assert agree[0]==agree[1]
        roles_held={a for c in roles for a in c}
        cases={}
        for v,own,fit,graph,shared in zip(VIEWS,donors,fits,graphs,agree,strict=True):
            supplied=[x for x in own if x.word in fit.familiar]
            q={}
            for name,subset in zip(CONDITIONS,(supplied,shared),strict=True):
                assert all(x.word in fit.familiar for x in subset)
                probs=ref.local_profiles(subset,fit,roles_held,audit)
                broad,same=recognized(roles,probs,graph)
                q[name]=dict(all=broad,same=same,donor_slots=len(subset),
                             donor_lines=len({x.line for x in subset}))
            cases[v]=q
        parts.append(dict(denominator=n,observed=events,same_pairs=g,cases=cases))
    return dict(anchor=archive,parts=parts)


def group_summary(parts):
    total=sum(x["denominator"] for x in parts)
    if not total:
        return None
    scale=Fraction(1000,total)
    same=sum(x["same_pairs"] for x in parts)*scale
    observed=sum(sum(x["observed"]) for x in parts)*scale
    rates={}
    for v in VIEWS:
        rates[v]={}
        for c in CONDITIONS:
            f=[p["cases"][v][c] for p in parts]
            a,b=[[sum(m[k][j] for m in f)*scale/Q for j in range(2)]
                 for k in ("all","same")]
            rates[v][c]=a,b
    return dict(same=same,observed=observed,rates=rates)


def aggregate(groups,v,cond):
    n=len(groups)
    same=sum(x["same"] for x in groups)/n
    observed=sum(x["observed"] for x in groups)/n
    a,b=[[sum(x["rates"][v][cond][k][j] for x in groups)/n for j in range(2)] for k in range(2)]
    return observed,same,a,b


def interval(moment,tight,audit):
    t,n,a,b=moment
    low,high=(1,0) if tight else (0,1)
    curr=(((ONE,),ONE),((-ONE,),ZERO),
          ((n-b[high],),t+MARGIN-a[low]),((b[low]-n,),MARGIN+a[high]-t))
    r=wide.interval(curr)
    if audit:
        top,bottom=ZERO,ONE
        e=((n-b[high],t+MARGIN-a[low]),(b[low]-n,MARGIN+a[high]-t))
        refused=False
        for slope,limit in e:
            if slope>0:
                bottom=min(bottom,limit/slope)
            elif slope<0:
                top=max(top,limit/slope)
            elif limit<0:
                refused=True
        expected=(top,bottom) if top<=bottom and not refused else None
        assert r==expected
    return r


def both(intervals):
    if not all(q is not None for q in intervals):
        return None
    left=max(q[0] for q in intervals)
    right=min(q[1] for q in intervals)
    return (left,right) if left<=right else None


def one_condition(groups,cond,audit):
    rows={}
    intervals=[[],[]]
    for v in VIEWS:
        t=aggregate(groups,v,cond)
        a,b=[interval(t,tight,audit) for tight in (False,True)]
        assert b is None or (a and a[0]<=b[0]<=b[1]<=a[1])
        intervals[0].append(a)
        intervals[1].append(b)
        rows[v]=dict(outward=wide.serialize(a),inward=wide.serialize(b),
            observed=float(t[0]),same_pairs=float(t[1]),independent=[float(x) for x in t[2]],
            same_independent=[float(x) for x in t[3]])
    a,b=[both(k) for k in intervals]
    decision="OVERLAP" if b is not None else "DISJOINT" if a is None else "OPEN"
    return dict(witnesses=rows,outward=wide.serialize(a),inward=wide.serialize(b),decision=decision)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    labs,fold_of=matched.view_pages(entries)
    ledger={}
    for f in sorted(set(fold_of.values())):
        fits=[ref.hidden.WidthFit([r for g,book in labs[v].items() if fold_of[g]!=f
                    for lines in book.values() for locus,words in lines.items()
                    for r in half.span(locus,words)]) for v in VIEWS]
        graphs=[ref.Graph(q.familiar,audit) for q in fits]
        common=fits[0].familiar&fits[1].familiar
        for g in sorted(fold_of):
            if fold_of[g]!=f:
                continue
            books=[labs[v].get(g,{}) for v in VIEWS]
            ledger[g]={p:page_result([b.get(p) for b in books],fits,graphs,common,audit)
                       for p in sorted(books[0].keys()|books[1].keys())}
            budget()
            checkpoint(dict(group=g,stage="MATCHED_ACTIVATION_GROUP",pages=len(ledger[g])))
    flat={g:[p for q in b.values() for p in q.get("parts",())] for g,b in ledger.items()}
    n=sum(p["same_pairs"] for a in flat.values() for p in a)
    ng=sum(any(p["same_pairs"]>0 for p in a) for a in flat.values())
    result=dict(ledger=ledger,source_policy_counts=policy,
                support=dict(pairs=n,groups=ng,passes=n>=200 and ng>=25),quanta=Q)
    prefix="MATCHED_EDIT_ACTIVATION_"
    if not result["support"]["passes"]:
        return result | dict(outcome=prefix+"UNASSESSABLE")
    summaries={g:x for g,b in flat.items() if (x:=group_summary(b)) is not None}
    outcome={c:one_condition(list(summaries.values()),c,audit) for c in CONDITIONS}
    statuses=[outcome[c]["decision"] for c in CONDITIONS]
    label=("TARGET_MATCH_SUFFICES" if statuses[0]=="OVERLAP" else
           "DONOR_MATCH_SUFFICES" if statuses==["DISJOINT","OVERLAP"] else
           "PERSISTS" if statuses==["DISJOINT","DISJOINT"] else "OPEN")
    deletions={}
    for g in summaries:
        q=[x for k,x in summaries.items() if k!=g]
        deletions[g]={c:one_condition(q,c,audit)["decision"] for c in CONDITIONS}
    return result | dict(outcome=prefix+label,comparison=outcome,deletions=deletions)


def qualify():
    matched.qualify()
    p=tuple(map(Fraction,(25,800)))
    m=(p[0],p[1],[Fraction(5),Fraction(5)],[Fraction(10),Fraction(10)])
    a=interval(m,False,False)
    assert a==(Fraction(17,790),Fraction(23,790)) and a==interval(m,True,True)
    assert both((a,(Fraction(1,4),Fraction(1,2)))) is None
    assert both((a,a))==a


def fixture():
    yield from matched.fixture()


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=600:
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
        assert result['support']['passes']
        assert all(q['witnesses']['IT_EVA']['observed']==q['witnesses']['ZL_EVA']['observed']
                   for q in result['comparison'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['matched line and word identities','equal observed combined rates',
                'exact summed interval constraints','both complete invented phases']))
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
