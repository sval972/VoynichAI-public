"""Compare independent, line, and page joint laws at the same word marginals."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1962 as full
from tools import E1963 as capacity

base,page,encode,markers=full.base,full.page,full.encode,full.markers
parity,half,pairing=full.parity,full.half,full.pairing
SOURCE,VIEWS=full.SOURCE,full.VIEWS
OUT="results/E1967"
REG="data/metadata/E1967_registration.json"
PROTOCOL="experiments/E1967_SHARED_WORD_PREFERENCES_PROTOCOL.md"
CODE="tools/E1967.py"
MODELS=("INDEPENDENT","LINE","PAGE")
METRICS=("TOTAL","DONOR_ABSENT","DONOR_PRESENT")


def log_joint(words,alpha,theta,audit):
    if audit:
        numerators=[]
        seen=Counter()
        for w in words:
            numerators.append(log2(alpha[w]+seen[w]))
            seen[w]+=1
    else:
        counts=Counter(words)
        numerators=[log2(alpha[w]+j) for w,n in counts.items() for j in range(n)]
    total=fsum(numerators)
    denominator=fsum(log2(theta+j) for j in range(len(words)))
    return total-denominator


def forecast_cells(target,donors,fit,audit):
    counts=defaultdict(Counter)
    for r in donors:
        counts[r.cell[:2]][r.word]+=1
    cells=defaultdict(lambda:defaultdict(list))
    for r in target:
        cells[r.cell[:2]][r.line].append(r.word)
    words=set(r.word for r in donors)
    result={}
    scores=[[] for _ in MODELS]
    for cell,by_line in sorted(cells.items()):
        prior=fit.fit(cell,audit)[0]
        actual=counts[cell]
        theta=full.MASS+actual.total()
        mean=full.blend(prior,actual,actual.total(),audit)
        alpha={w:full.MASS*p+actual[w] for w,p in prior.items()}
        assert sum(alpha.values())==theta
        assert all(q==alpha[w]/theta for w,q in mean.items())
        entire=[w for ws in by_line.values() for w in ws]
        scores[0].append(fsum(log2(mean[w]) for w in entire))
        scores[1].append(fsum(log_joint(ws,alpha,theta,audit) for ws in by_line.values()))
        scores[2].append(log_joint(entire,alpha,theta,audit))
        known=tuple(sorted(mean))
        absent=tuple(w not in words for w in known)
        absent_mass=sum((mean[w] for w,b in zip(known,absent,strict=True) if b),Fraction())
        result[cell]=dict(law=capacity.pack(mean,known),absent=absent,theta=theta,
                          absent_mass=absent_mass,support_size=len(known))
    return result,[round(fsum(s),8) for s in scores],words


def moments(target,cells,donors,audit):
    den,repeat,opportunities=full.cross_counts(target,audit)
    observed_absent=capacity.absent_matches(target,donors,audit)
    assert 0<=observed_absent<=repeat
    baseline=[Fraction() for _ in METRICS]
    added=[Fraction() for _ in METRICS]
    support=0
    for (a,b),n in sorted(opportunities.items()):
        x,y=cells[a],cells[b]
        assert x["absent"]==y["absent"]
        raw=capacity.pair_moments(x["law"],y["law"],x["absent"],audit)
        for j,p in enumerate(raw):
            baseline[j]+=n*p
        if a==b and x["support_size"]>1:
            support+=n
            masses=(Fraction(1),x["absent_mass"],1-x["absent_mass"])
            for j,(m,p) in enumerate(zip(masses,raw,strict=True)):
                assert p<=m
                added[j]+=n*(m-p)/(x["theta"]+1)
    assert baseline[0]==sum(baseline[1:]) and added[0]==sum(added[1:])
    static=[a+b for a,b in zip(baseline,added,strict=True)]
    assert 0<=support<=den and static[0]<=den
    return dict(pair_opportunities=den,observed=[repeat,observed_absent,repeat-observed_absent],support=support,
                expected=[[round(float(x),10) for x in v] for v in (baseline,baseline,static)])


def forecast_page(rows,fit,audit):
    frame=parity.divide(rows,audit)
    stock=sha256(encode([[r.line,r.index,r.head,r.tail,r.cell] for r in rows])).hexdigest()
    out=dict(original_slots=len(rows),original_stock_sha=stock)
    if not frame:
        return out | dict(status="INSUFFICIENT_PARITY_LINES")
    known=[[r for r in seq if r.word in fit.familiar] for seq in frame]
    parts=[]
    for i,targets in enumerate(known):
        conditions,scores,donors=forecast_cells(targets,known[1-i],fit,audit)
        rates=moments(targets,conditions,donors,audit)
        id_sha=sha256(encode([(r.line,r.index) for r in targets])).hexdigest()
        parts.append(rates | dict(scores=scores,slots=len(frame[i]),familiar=len(targets),
                                   known_sha256=id_sha,line_count=len({r.line for r in frame[i]})))
    return out | dict(status="SCORED",parts=parts)


def comparisons(ledger,seed,audit):
    scores={}
    for i,(a,b) in enumerate(((2,0),(2,1),(1,0))):
        values={g:fsum(r["scores"][a]-r["scores"][b] for r in rows)/n
                for g,rows in ledger.items() if (n:=sum(r["familiar"] for r in rows))}
        name=MODELS[a]+"_OVER_"+MODELS[b]
        scores[name]=pairing.interval(values,seed+i,audit,.02)
    rates={}
    for i,k in enumerate(METRICS):
        rates[k]={}
        for j,name in enumerate(MODELS):
            values={g:1000*(sum(r["observed"][i] for r in rows)-fsum(r["expected"][j][i] for r in rows))/n
                    for g,rows in ledger.items() if (n:=sum(r["pair_opportunities"] for r in rows))}
            rates[k][name]=pairing.interval(values,seed+10*i+5+j,audit,1)
    return dict(score=scores,rate_residual=rates)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for view in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        folds_at={}
        for locus,r in sorted(entries[view].items()):
            g,f=r["group"],r["fold"]
            assert folds_at.setdefault(g,f)==f
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        ledger={}
        for f in sorted(set(folds_at.values())):
            fitting=[r for g,book in groups.items() if folds_at[g]!=f for rows in book.values() for r in rows]
            fit=full.JointFit(fitting)
            for g,book in sorted(groups.items()):
                if folds_at[g]!=f:
                    continue
                budget()
                ledger[g]={p:forecast_page(rows,fit,audit) for p,rows in book.items()}
                checkpoint(dict(view=view,group=g,stage="HELD_JOINT_WORD_GROUP",pages=len(book)))
        flat={g:full.all_parts(book) for g,book in ledger.items()}
        counts={g:sum(r["support"] for r in rows) for g,rows in flat.items()}
        n=sum(counts.values())
        ng=sum(k>0 for k in counts.values())
        views[view]=dict(ledger=ledger,support=dict(pairs=n,groups=ng,by_group=counts,passes=n>=200 and ng>=25))
    prefix="SHARED_WORD_PREFERENCES_"
    result=dict(views=views,source_policy_counts=policy)
    if not all(v["support"]["passes"] for v in views.values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    for vi,view in enumerate(VIEWS):
        r=views[view]
        parts={g:full.all_parts(book) for g,book in r["ledger"].items()}
        r["comparison"]=comparisons(parts,1967000+100*vi,audit)
    all_scores=[v["comparison"]["score"] for v in views.values()]
    page_score=all(x["PAGE_OVER_INDEPENDENT"]["positive"] and x["PAGE_OVER_LINE"]["positive"] for x in all_scores)
    line_score=all(x["LINE_OVER_INDEPENDENT"]["positive"] and x["PAGE_OVER_LINE"]["negative"] for x in all_scores)
    rates=all(v["comparison"]["rate_residual"][k]["PAGE"]["equivalent"]
              for v in views.values() for k in METRICS[:2])
    verdict=("PAGE_JOINT" if page_score and rates else "PAGE_SCORE_ONLY" if page_score
             else "LINE_SCORE_ONLY" if line_score else "OPEN")
    return result | dict(outcome=prefix+verdict)


def qualify():
    capacity.qualify()
    alpha={"a":Fraction(1),"b":Fraction(1)}
    for n in range(1,6):
        options=list(product(alpha,repeat=n))
        a=[log_joint(x,alpha,2,False) for x in options]
        b=[log_joint(x,alpha,2,True) for x in options]
        assert a==b and abs(fsum(2**x for x in a)-1)<1e-12
    same=2**log_joint(("a","a"),alpha,2,False)+2**log_joint(("b","b"),alpha,2,False)
    assert abs(same-2/3)<1e-12
    assert 2**log_joint(("a",),alpha,2,True)==1/2


def fixture():
    yield from capacity.fixture()


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=360:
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
        assert result['outcome'] in ('SHARED_WORD_PREFERENCES_PAGE_SCORE_ONLY','SHARED_WORD_PREFERENCES_PAGE_JOINT')
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['normalized complete held joint density','exact fixed-marginal pair checks',
                'invented cross-line concentration','both full-size invented phases']))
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
