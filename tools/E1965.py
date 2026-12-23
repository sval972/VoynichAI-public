"""Compare sharp donor-absent repeat ceilings under nested typed scopes."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from tools import E1964 as matched
from tools import E1963 as capacity

base,page,encode,markers=matched.base,matched.page,matched.encode,matched.markers
parity,half,pairing=matched.parity,matched.half,matched.pairing
SOURCE,VIEWS=matched.SOURCE,matched.VIEWS
OUT="results/E1965"
REG="data/metadata/E1965_registration.json"
PROTOCOL="experiments/E1965_NESTED_DONOR_CEILING_PROTOCOL.md"
CODE="tools/E1965.py"
CONDITIONS=("SHARED_LOCI","FULL")


def abs_capacity(opportunities,fit,known_donors):
    by_width=defaultdict(dict)
    for (a,b),n in sorted(opportunities.items()):
        by_width[a[0]][a,b]=n
    maximum=Fraction(0)
    witnesses=[]
    for width,ops in sorted(by_width.items()):
        cells=sorted({c for p in ops for c in p})
        options={c:fit.vectors(c,Counter())[0] for c in cells}
        absent=tuple(w not in known_donors for w in fit.words[width])
        best,picks=capacity.role_capacity(ops,options,absent,fit.audit)
        maximum+=best[1]
        witnesses.append((width,cells,picks[1]))
    return maximum,sha256(encode(witnesses)).hexdigest()


def nested_part(target,donors,shared,fit,den,ops):
    known=[r for r in donors if r.word in fit.familiar]
    masks=({r.word for r in known if r.line in shared},{r.word for r in known})
    states={}
    for name,mask in zip(CONDITIONS,masks,strict=True):
        obs=capacity.absent_matches(target,mask,fit.audit)
        bound,witness=abs_capacity(ops,fit,mask)
        assert 0<=obs<=den and 0<=bound<=den
        states[name]=dict(absent_repeats=obs,ceiling=round(float(bound),10),ceiling_vertex_sha256=witness)
    x,y=[states[k] for k in CONDITIONS]
    assert x["absent_repeats"]>=y["absent_repeats"] and x["ceiling"]>=y["ceiling"]
    assert masks[0]<=masks[1]
    return states,masks[1]-masks[0]


def page_test(lines,known,fits,audit):
    anchor=matched.page_result(lines,known,audit)
    if "parts" not in anchor:
        return dict(anchor=anchor)
    frames=[matched.describe(x,audit)[0] for x in lines]
    agreement={p for p in lines[0].keys()&lines[1].keys() if lines[0][p]==lines[1][p]}
    out=[]
    for i,q in enumerate(anchor["parts"]):
        target=[r for r in frames[0][i] if r.line in agreement and r.word in known]
        assert target==[r for r in frames[1][i] if r.line in agreement and r.word in known]
        assert sha256(encode([(r.line,r.index) for r in target])).hexdigest()==q["target_sha256"]
        den,repeats,ops=capacity.previous.cross_counts(target,audit)
        assert (den,repeats)==(q["denominator"],q["same_word_pairs"])
        native=[frame[1-i] for frame in frames]
        loci=[{r.line for r in donor} for donor in native]
        shared=loci[0]&loci[1]
        conditions={}
        converted={}
        for v,rows in zip(VIEWS,native,strict=True):
            conditions[v],converted[v]=nested_part(target,rows,shared,fits[v],den,ops)
            k="IT" if v=="ZL_EVA" else "ZL"
            assert conditions[v]["FULL"]["absent_repeats"]==q["repeat_categories"]["BOTH_ABSENT"]+sum(
                q["repeat_categories"][k+suffix] for suffix in ("_EXCLUSIVE","_SHARED_LOCUS"))
        move_width={len(w) for w in converted["IT_EVA"]&known}
        support=sum(n for (a,b),n in ops.items() if a[0] in move_width)
        out.append(dict(conditions=conditions,denominator=den,support=support))
    return dict(anchor=anchor,parts=out)


def group_effects(ledger,audit):
    out={}
    for k,v in enumerate(VIEWS):
        values={s:{} for s in (*CONDITIONS,"SHORTFALL_DROP","OBSERVED_DROP","CEILING_DROP")}
        for g,parts in ledger.items():
            n=sum(p["denominator"] for p in parts)
            if not n:
                continue
            y={}
            for s in CONDITIONS:
                states=[p["conditions"][v][s] for p in parts]
                obs=sum(p["absent_repeats"] for p in states)
                cap=fsum(p["ceiling"] for p in states)
                y[s]=obs,cap
                values[s][g]=1000*(obs-cap)/n
            x0,x1=y["SHARED_LOCI"]
            y0,y1=y["FULL"]
            values["OBSERVED_DROP"][g]=1000*(x0-y0)/n
            values["CEILING_DROP"][g]=1000*(x1-y1)/n
            values["SHORTFALL_DROP"][g]=values["SHARED_LOCI"][g]-values["FULL"][g]
        out[v]={s:pairing.interval(a,1965000+30*k+j,audit,1.000001) for j,(s,a) in enumerate(values.items())}
    return out


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,fold_of=matched.view_pages(entries)
    ledger={}
    for f in sorted(set(fold_of.values())):
        fits={}
        for v in VIEWS:
            fitting=[r for g,book in views[v].items() if fold_of[g]!=f for lines in book.values()
                     for locus,words in lines.items() for r in half.span(locus,words)]
            fits[v]=capacity.CapFit(fitting,audit)
        known=fits[VIEWS[0]].familiar&fits[VIEWS[1]].familiar
        for g in sorted(fold_of):
            if fold_of[g]!=f:
                continue
            books=[views[v].get(g,{}) for v in VIEWS]
            ledger[g]={p:page_test([b.get(p) for b in books],known,fits,audit)
                       for p in sorted(books[0].keys()|books[1].keys())}
            budget()
            checkpoint(dict(group=g,stage="NESTED_DONOR_SCOPE",pages=len(ledger[g])))
    flat={g:[p for d in book.values() for p in d.get("parts",())] for g,book in ledger.items()}
    counts={g:sum(p["support"] for p in parts) for g,parts in flat.items()}
    n=sum(counts.values())
    ng=sum(x>0 for x in counts.values())
    result=dict(ledger=ledger,source_policy_counts=policy,
                support=dict(pairs=n,groups=ng,by_group=counts,passes=n>=200 and ng>=25))
    prefix="NESTED_DONOR_CEILING_"
    if not result["support"]["passes"]:
        return result | dict(outcome=prefix+"UNASSESSABLE")
    effects=group_effects(flat,audit)
    it=effects["IT_EVA"]
    drop=it["SHORTFALL_DROP"]
    verdict=("VERDICT_CHANGE" if drop["positive"] and it["SHARED_LOCI"]["positive"] and
             not it["FULL"]["positive"] else "SHIFT_ONLY" if drop["positive"] else
             "NEGATIVE_SHIFT" if drop["negative"] else "EQUIVALENT" if drop["equivalent"] else "OPEN")
    return result | dict(outcome=prefix+verdict,comparison=effects)


def qualify():
    matched.qualify()
    capacity.qualify()
    a,b=tuple(half.span("f1r.1",("aaaa","aabb")))
    c,d=tuple(half.span("f2r.2",("aaaa","aabb")))
    for audit in (False,True):
        fit=capacity.CapFit([a,b,c,d],audit)
        ops={(a.cell[:2],a.cell[:2]):10}
        both,_=abs_capacity(ops,fit,set())
        one,_=abs_capacity(ops,fit,{"aaaa"})
        none,_=abs_capacity(ops,fit,{"aaaa","aabb"})
        assert both>=one>none==0


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(parity.ALPHABET)}
    for row,split,folds in matched.fixture():
        ordinal=int(row["locus_id"].rsplit(".",1)[1])
        if row["view"].startswith("IT|") and ordinal>8:
            word=("aabaaa","babaab")[1-ordinal%2]
            words=[word]*8
            units=[["A"+code[c] for c in w] for w in words]
            spans=[[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(v)] for v in units]
            row=row | dict(tokens=words,units=units,spans=spans)
        yield row,split,folds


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
        assert result['outcome']=='NESTED_DONOR_CEILING_VERDICT_CHANGE'
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact shared targets and donor visibility','nested rational ceiling monotonicity',
                'planted coverage-dependent change in the family verdict','both full-size invented phases']))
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
