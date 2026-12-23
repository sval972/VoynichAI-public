"""Fit two matched class odds tilts for finite half pairing."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, gcd
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1947 as classes

detail, pairing, half = classes.detail, classes.pairing, classes.half
base, page, encode, markers = classes.base, classes.page, classes.encode, classes.markers
VIEWS, ORIENTATIONS = classes.VIEWS, classes.ORIENTATIONS
SOURCE, DFA = classes.SOURCE, classes.DFA
fixed_rule, control = classes.fixed_rule, classes.control
OUT = "results/E1948"
REG = "data/metadata/E1948_registration.json"
PROTOCOL = "experiments/E1948_GRAMMAR_ODDS_PAIRING_PROTOCOL.md"
CODE = "tools/E1948.py"
MODELS = ("JOIN","ALPHABET","GRAMMAR","BOTH")
CLASS_TESTS = (1,2)
SCALE = 2**20
LIMIT = SCALE*SCALE*2**16


def classifications(fixed,candidates,ori,category):
    if ori=="HEAD_FIXED":
        return tuple(category(fixed+b) for b in candidates)
    return tuple(category(b+fixed) for b in candidates)


def training_counts(pages, law, category, view, budget):
    hist = [Counter(),Counter()]
    successes = [0,0]
    for group,literal,rows in pages:
        budget()
        for cell,_,fixed,actual,names,stock,matrices in detail.prepare(rows,law):
            order=list(range(len(actual)))
            pairing.rng_for("slot order",view,group,literal,law.orientation,*cell,-1).shuffle(order)
            remaining=stock.copy()
            for i in order:
                labels=classifications(fixed[i],names,law.orientation,category)
                mass=[0,0,0]
                for n,w,k in zip(remaining,matrices[i][0],labels,strict=True):
                    mass[k]+=n*w
                totals=sum(mass)
                observed=labels[actual[i]]
                for axis,floor in enumerate(CLASS_TESTS):
                    inside=sum(mass[floor:])
                    if 0<inside<totals:
                        ticket=max(1,min(SCALE-1,(inside*SCALE+totals//2)//totals))
                        hist[axis][ticket]+=1
                        successes[axis]+=observed>=floor
                remaining[actual[i]]-=1
            assert not any(remaining)
    return hist,successes


def fitted_multiplier(hist,successes,audit):
    # A matched success/failure pair at prior odds one regularizes both fits.
    values=sorted((p,k) for p,k in (hist+Counter({SCALE//2:2})).items())
    target=successes+1

    def gradient(t):
        if audit:
            terms=(k*(t*p/(SCALE*(SCALE-p)+t*p)) for p,k in values)
        else:
            factor=t/SCALE
            terms=(k*(factor*p/(SCALE-p+factor*p)) for p,k in values)
        return target-fsum(terms)

    low,high=0,SCALE
    while gradient(high)>0:
        low,high=high,2*high
        assert high<=LIMIT
    while high-low>1:
        mid=(low+high)//2
        if gradient(mid)>0:
            low=mid
        else:
            high=mid
    assert gradient(low)>=0 and gradient(high)<=0
    return high


def modified_cells(cells,orientation,category,fit):
    for cell,slots,fixed,actual,names,stock,matrices in cells:
        changed=[]
        for a,rows in zip(fixed,matrices,strict=True):
            labels=classifications(a,names,orientation,category)
            join=rows[0]
            rivals=[]
            for floor,odds in zip(CLASS_TESTS,fit,strict=True):
                weights=tuple(w*(odds if k>=floor else SCALE) for w,k in zip(join,labels,strict=True))
                factor=gcd(*weights)
                rivals.append(tuple(w//factor for w in weights))
            changed.append((join,*rivals,rows[3]))
        yield cell,slots,fixed,actual,names,stock,tuple(changed)


def summary(ledger,seed,audit):
    lengths={g:sum(r["slots"] for r in pages.values()) for g,pages in ledger.items()}
    scores={}
    contrast=((2,1),(2,0),(2,3),(1,0),(3,0))
    for j,(a,b) in enumerate(contrast):
        differences={g:fsum(r["scores"][a]-r["scores"][b] for r in pages.values())/lengths[g]
                     for g,pages in ledger.items()}
        scores[MODELS[a]+"_OVER_"+MODELS[b]]=pairing.interval(differences,seed+j,audit,.02)
    rates={}
    for i,(metric,margin,direction) in enumerate(detail.METRICS):
        den={g:sum(r["denominators"][i] for r in pages.values()) for g,pages in ledger.items()}
        observed={g:Fraction(1000*sum(r["observed"][i] for r in pages.values()),den[g])
                  for g,pages in ledger.items() if den[g]}
        rates[metric]={}
        for j,m in enumerate(MODELS):
            by_group={g:[Fraction(1000*sum(r["cohorts"][j][k][i] for r in pages.values()),den[g])
                         for k in range(detail.DRAWS)] for g,pages in ledger.items() if g in observed}
            averages={g:sum(v)/len(v) for g,v in by_group.items()}
            by_draw=[float(sum(v[k] for v in by_group.values())/len(by_group)) for k in range(detail.DRAWS)]
            gaps={g:float(direction*(averages[g]-o)) for g,o in observed.items()}
            info=pairing.interval(gaps,seed+10+4*i+j,audit,margin)
            rates[metric][m]=info | dict(observed=float(sum(observed.values())/len(observed)),
                expected=float(sum(averages.values())/len(averages)),cohort_range=[min(by_draw),max(by_draw)])
    return dict(scores=scores,rates=rates)


def evaluate(raw,dfa,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    category=classes.classify(dfa,audit,owned)
    views,prepared={},{}
    for view in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[view].items()):
            g,f=r["group"],r["fold"]
            assert f==fold_of.setdefault(g,f)
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        views[view]={}
        for orientation in ORIENTATIONS:
            ledgers,books,vocabulary,support={},{},{},{}
            for f in sorted(set(fold_of.values())):
                fit_pages=[(g,p,rows) for g,book in groups.items() if fold_of[g]!=f for p,rows in book.items()]
                fit_rows=[z[2] for z in fit_pages]
                law=detail.Associations(fit_rows,orientation,audit)
                hist,wins=training_counts(fit_pages,law,category,view,budget)
                odds=[fitted_multiplier(t,s,audit) for t,s in zip(hist,wins,strict=True)]
                vocab={slot.word for rows in fit_rows for slot in rows}
                ledgers[f]=dict(odds_numerator=odds,odds_denominator=SCALE,success=wins,
                    variable=[h.total() for h in hist],fit_hist_sha=sha256(encode([sorted(h.items()) for h in hist])).hexdigest())
                checkpoint(dict(view=view,orientation=orientation,stage="FROZEN_ODDS_FITTED",fold=f,**ledgers[f]))
                for g,pages in groups.items():
                    if fold_of[g]!=f:
                        continue
                    books[g]={}
                    vocabulary[g]=vocab
                    support[g]=[0,0]
                    for p,rows in pages.items():
                        budget()
                        cells=list(modified_cells(detail.prepare(rows,law),orientation,category,odds))
                        books[g][p]=cells
                        for cell in cells:
                            for matrix in cell[-1]:
                                for k in range(2):
                                    support[g][k]+=matrix[k+1]!=matrix[0]
            slots=[sum(x[i] for x in support.values()) for i in range(2)]
            groups_with=[sum(x[i]>0 for x in support.values()) for i in range(2)]
            gate=slots[1]>=200 and groups_with[1]>=25
            views[view][orientation]=dict(fits=ledgers,support=dict(slots=slots,groups=groups_with,
                                                                  by_group=support,passes=gate))
            checkpoint(dict(view=view,orientation=orientation,stage="GRAMMAR_VARIATION",slots=slots,groups=groups_with))
            prepared[view,orientation]=groups,books,vocabulary
    prefix="LEARNED_GRAMMAR_ODDS_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    superiority,equivalence,adequacy=[],[],[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            groups,books,vocabulary=prepared[view,orientation]
            ledger={}
            for g,pages in groups.items():
                ledger[g]={p:detail.cohort_page(rows,books[g][p],vocabulary[g],orientation,
                            (view,g,p,orientation),audit,budget) for p,rows in pages.items()}
                checkpoint(dict(view=view,orientation=orientation,stage="GROUP_COHORTS",group=g,pages=len(pages)))
            info=summary(ledger,1948000+100*vi+40*oi,audit)
            superiority.append(info["scores"]["GRAMMAR_OVER_ALPHABET"]["positive"])
            equivalence.append(info["scores"]["GRAMMAR_OVER_BOTH"]["equivalent"])
            adequacy.append(all(info["rates"][m]["GRAMMAR"]["equivalent"] for m in ("EXACT","UNFAMILIAR")))
            views[view][orientation].update(ledger=ledger,comparison=info)
    verdict="JOINT" if all(superiority) and all(adequacy) else (
            "MATCHED_DETAIL_SCORE" if all(superiority) and all(equivalence) else
            "SCORE_ONLY" if all(superiority) else "OPEN")
    return dict(outcome=prefix+verdict,views=views,source_policy_counts=policy,cohorts=detail.DRAWS)


def qualify():
    for audit in (False,True):
        assert abs(fitted_multiplier(Counter(),0,audit)-SCALE)<=1
        assert abs(fitted_multiplier(Counter({SCALE//2:10}),5,audit)-SCALE)<=1
        value=fitted_multiplier(Counter({SCALE//2:10}),8,audit)
        expected=Fraction(9,3)
        assert abs(Fraction(value,SCALE)-expected)<=Fraction(1,SCALE)
        assert fitted_multiplier(Counter({SCALE//4:10}),1,audit)<SCALE
        assert fitted_multiplier(Counter({SCALE-1:10000}),0,audit)==1
        assert fitted_multiplier(Counter({1:10000}),10000,audit)>SCALE**2
        toy=control.toy_dfa(["abc","aaa","cba"],list("abc"))
        category=classes.classify(toy,audit,True)
        assert classifications("a",("aa","bc","bb","bd"),"HEAD_FIXED",category)==(2,2,1,0)
        cell=((3,0),None,("a",),None,("aa","bc","bb","bd"),None,[((1,1,1,1),)*4])
        variants=next(modified_cells([cell],"HEAD_FIXED",category,(2*SCALE,2*SCALE)))[-1][0]
        assert variants[1:3]==((2,2,2,1),(2,2,1,1))


def fixture(out):
    path=out+"/invented.jsonl.gz"
    accepted=set()
    with gzip.open(ROOT/path,"xb") as stream:
        for row,split,folds in detail.fixture():
            stream.write(encode(row))
            accepted.update(row["tokens"])
    dfa=out+"/invented_dfa.json"
    base.write(dfa,control.toy_dfa(sorted(accepted),list("abcd")))
    return {path:base.sha(path),dfa:base.sha(dfa)},split,folds


def run_once(paths,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned,source=paths))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<600,"RESOURCE_CAP"

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress, (
                ROOT/out/f"{phase}_source_journal.jsonl").open("xb") as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2

            def intake(path,digest,dfa):
                budget()
                assert path not in consumed and paths[path]==digest
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                if dfa:
                    return fixed_rule.read_archive(path,digest,True)
                return markers.edits.read_archive(path,digest,True)

            (text,td),(grammar,gd) = paths.items()
            assert text.endswith(".jsonl.gz") and grammar.endswith("_dfa.json" if owned else "/dfa.json")
            result = evaluate(intake(text,td,False),intake(grammar,gd,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        paths,split,folds = fixture(out)
        for audit in (False,True):
            receipt = run_once(paths,split,folds,out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result = base.readgz(out+"/producer.json.gz")
        assert all(v["support"]["passes"] for panel in result["views"].values() for v in panel.values())
        assert all(v["comparison"]["scores"]["GRAMMAR_OVER_ALPHABET"]["positive"] for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["exact common-odds analytic fixtures and known category weights","separate normalized alphabets and grammar",
                "stable integer ticket roots and full held odds","both full-sized invented paths"]))
    print(out+"/qualification.json")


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
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
