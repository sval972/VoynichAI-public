"""Test near versus distant line spellings with identical donor stock."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1939 as parity
from tools import E1959 as previous
from tools import E1960 as historical

base,page,encode,markers = parity.base,parity.page,parity.encode,parity.markers
half,pairing = parity.half,previous.pairing
SOURCE = parity.SOURCE
OUT = "results/E1961"
REG = "data/metadata/E1961_registration.json"
PROTOCOL = "experiments/E1961_LINE_PROXIMITY_PROTOCOL.md"
CODE = "tools/E1961.py"
VIEWS,ORIENTATIONS = parity.VIEWS,parity.ORIENTATIONS
MODELS = ("UNIFORM","NEAR","FAR")
MARGIN = .02


def ordinal(line):
    return int(line.rsplit(".",1)[1])


def mixtures(base_law,donors,position,audit):
    assert donors
    m=len(donors)
    pairs=[(abs(p-position),v) for p,v in donors]
    lo=min(d for d,_ in pairs)
    hi=max(d for d,_ in pairs)
    assert lo>0
    span=hi-lo
    weights=((d,v,max(1,span+2*(hi-d)),max(1,span+2*(d-lo))) for d,v in pairs)
    uniform,near,far=Counter(),Counter(),Counter()
    for _,v,n,f in weights:
        uniform[v]+=1
        near[v]+=n
        far[v]+=f
    result=[]
    for counts in (uniform,near,far):
        den=counts.total()
        assert counts.keys()<=base_law.keys() and den>0
        if audit:
            q={v:(20*p*den+m*counts[v])/((20+m)*den) for v,p in base_law.items()}
        else:
            weight=Fraction(m,20+m)
            q={v:(1-weight)*p+weight*Fraction(counts[v],den) for v,p in base_law.items()}
        assert sum(q.values())==1
        result.append(q)
    return tuple(result)


def score_part(target,donors,fit,audit):
    lookup=defaultdict(list)
    for row in donors:
        if row.word in fit.words:
            a,b=historical.fragments(row.word,fit.orientation)
            lookup[len(row.word),a].append((ordinal(row.line),b))
    scores=[[] for _ in MODELS]
    familiar=0
    informative=[]
    for row in target:
        if row.word not in fit.words:
            continue
        familiar+=1
        a,b=historical.fragments(row.word,fit.orientation)
        w=len(row.word)
        donor=lookup.get((w,a))
        if not donor:
            continue
        laws=mixtures(fit.known_probabilities(w,a),donor,ordinal(row.line),audit)
        if len({tuple(q.values()) for q in laws})<2:
            continue
        informative.append((row.line,row.index,len(donor)))
        for terms,q in zip(scores,laws,strict=True):
            terms.append(log2(q[b]))
    return dict(slots=len(target),familiar=familiar,active=len(informative),
        active_sha256=sha256(encode(informative)).hexdigest(),
        scores=[round(fsum(x),8) for x in scores],
        lines=len({x.line for x in target}),donors=len(donors))


def page_result(rows,fit,audit):
    geometry=parity.divide(rows,audit)
    stock=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest()
    if not geometry:
        return dict(status="INSUFFICIENT_PARITY_LINES",original_slots=len(rows),original_stock_sha=stock)
    parts=[]
    for i,target in enumerate(geometry):
        donors=geometry[1-i]
        assert not {x.line for x in target}&{x.line for x in donors}
        # Keep page and line eligibility on the complete original projection.
        parts.append(score_part(target,donors,fit,audit))
    return dict(status="SCORED",original_slots=len(rows),original_stock_sha=stock,parts=parts,
                active=sum(p["active"] for p in parts))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for view in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[view].items()):
            g,f=r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f
            words=r["tokens"]
            if audit:
                retained=list(half.span(locus,words))[1:]
            else:
                retained=list(previous.projection.tail_slots(locus,words[1:]))
            groups[g][r["page"]].extend(retained)
        size=[len(entries[view]),sum(len(rows) for book in groups.values() for rows in book.values())]
        if not owned:
            assert tuple(size)==tuple(previous.projection.EXPECTED["TRAIN"][view])
        checkpoint(dict(view=view,stage="NONINITIAL_SCOPE",lines=size[0],slots=size[1]))
        views[view]={}
        for orientation in ORIENTATIONS:
            ledger={}
            fit_sizes={}
            for f in sorted(set(fold_of.values())):
                fitting=[r.word for g,book in groups.items() if fold_of[g]!=f
                         for rows in book.values() for r in rows if len(r.word)>1]
                fit=historical.HistoricalJoin(fitting,orientation,audit)
                fit_sizes[f]=dict(slots=len(fitting),vocabulary=len(fit.words))
                for g,book in sorted(groups.items()):
                    if fold_of[g]!=f:
                        continue
                    budget()
                    ledger[g]={p:page_result(rows,fit,audit) for p,rows in book.items()}
                    checkpoint(dict(view=view,orientation=orientation,group=g,
                        stage="LINE_PROXIMITY_SUPPORT",scored_pages=sum("parts" in r for r in ledger[g].values()),
                        informative=sum(r.get("active",0) for r in ledger[g].values())))
                historical.HistoricalJoin.known_probabilities.cache_clear()
            active={g:sum(p.get("active",0) for p in book.values()) for g,book in ledger.items()}
            n=sum(active.values())
            ng=sum(x>0 for x in active.values())
            views[view][orientation]=dict(ledger=ledger,source_shape=size,fit_sizes=fit_sizes,
                support=dict(slots=n,groups=ng,by_group=active,passes=n>=200 and ng>=25))
    prefix="LINE_PROXIMITY_"
    result=dict(views=views,source_policy_counts=policy)
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    marks=[]
    for vi,(view,by_orientation) in enumerate(views.items()):
        for oi,(orientation,r) in enumerate(by_orientation.items()):
            active=r["support"]["by_group"]
            comparison={}
            for i,(a,b) in enumerate(((1,0),(1,2),(2,0))):
                values={g:fsum(p["scores"][a]-p["scores"][b] for d in book.values()
                               for p in d.get("parts",()))/active[g]
                        for g,book in r["ledger"].items() if active[g]}
                name=MODELS[a]+"_OVER_"+MODELS[b]
                comparison[name]=pairing.interval(values,1961000+100*vi+20*oi+i,audit,MARGIN)
            r["comparison"]=comparison
            marks.append(comparison)
    verdict=("NEAR" if all(r["NEAR_OVER_UNIFORM"]["positive"] and r["NEAR_OVER_FAR"]["positive"] for r in marks)
             else "FAR" if all(r["FAR_OVER_UNIFORM"]["positive"] and r["NEAR_OVER_FAR"]["negative"] for r in marks)
             else "EQUIVALENT" if all(x["equivalent"] for r in marks for x in r.values())
             else "OPEN")
    return result | dict(outcome=prefix+verdict)


def qualify():
    previous.qualify()
    base_law={"aa":Fraction(1,2),"ab":Fraction(1,2)}
    observed=[(1,"aa"),(9,"ab")]
    probs=mixtures(base_law,observed,3,False)
    assert probs==mixtures(base_law,observed,3,True)
    assert probs[1]["aa"]>probs[0]["aa"]>probs[2]["aa"]
    assert probs[0]["aa"]==Fraction(1,2)
    assert len({p["aa"] for p in mixtures(base_law,observed,5,False)})==1


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(parity.ALPHABET)}
    heads=("aab","bab","cab","dab")
    tails=("aaa","aab","aac","aad")
    for row,split,folds in parity.fixture():
        locus=row["locus_id"]
        literal=locus.rsplit(".",1)[0]
        shift=(sha256(literal.encode()).digest()[0]+(ordinal(locus)-1)//7)%4
        words=[heads[j]+tails[(j+shift)%4] for j in tuple(range(4))*8]
        units=[["A"+code[c] for c in w] for w in words]
        spans=[[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(v)] for v in units]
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
        assert result['outcome']=='LINE_PROXIMITY_NEAR'
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['disjoint original line parities','exact matched memory and tied distances',
                'planted near-line preference','both full-size invented phases']))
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
