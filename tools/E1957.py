"""Bound repeat counts while preserving fixed marginals and relative identity."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1956 as earlier

local,opened,pairing,half,parity = earlier.local,earlier.opened,earlier.pairing,earlier.half,earlier.parity
base,page,encode,markers = earlier.base,earlier.page,earlier.encode,earlier.markers
fixed_rule,control = earlier.fixed_rule,earlier.control
SOURCE,DFA = earlier.SOURCE,earlier.DFA
VIEWS,ORIENTATIONS,ALPHABET = earlier.VIEWS,earlier.ORIENTATIONS,earlier.ALPHABET
OUT="results/E1957"
REG="data/metadata/E1957_registration.json"
PROTOCOL="experiments/E1957_IDENTITY_PRESERVING_REPEAT_CAPACITY_PROTOCOL.md"
CODE="tools/E1957.py"
MODELS=("INDEPENDENT","DYAD_CEILING","LATENT_OUTER_CEILING","DOMINANT_INDEPENDENT")


def permissible(p,t):
    residual=[u-t*u*u for u in p]
    n=sum(residual)
    return min(residual)>=0 and n>=2*max(residual)


def pair_capacity(p,audit):
    assert min(p)>0 and sum(p)==1
    square=sum(u*u for u in p)
    largest=max(p)
    if audit:
        limits=[Fraction(1,largest)]
        for u in p:
            gap=square-2*u*u
            if gap>0:
                limits.append((1-2*u)/gap)
        top=min(limits)
        assert permissible(p,top) and not permissible(p,top+Fraction(1,10**8))
    else:
        top=min([1/largest,*[(1-2*u)/(square-2*u*u) for u in p if 2*u*u<square]])
    assert 1<=top and square<=square*top<=1
    exact_pair=square*top
    dominant=largest>Fraction(1,2)
    return square,exact_pair,square if dominant else exact_pair,dominant


def round_terms(values):
    return round(fsum(map(float,values)),10)


def side(rows,law,audit):
    by_shape=defaultdict(list)
    for x in rows:
        w,r,_=x.cell
        if w>1 and x.word in law.known[0]:
            a,_=pairing.bridge.fragments(x,law.orientation)
            by_shape[w,r,a].append(x)
    compatible,obs,dom_n,dom_hits,support=0,0,0,0,0
    expectations=[[] for _ in MODELS]
    for (w,r,a),items in sorted(by_shape.items()):
        lines=Counter(x.line for x in items)
        n=half.choose(len(items))-sum(half.choose(size) for size in lines.values())
        if not n:
            continue
        hits=earlier.same_shape_hits(items,law.orientation,audit).total()
        words,_,_=law.known_models(w,r,a)
        independent,pair,outer,dom=pair_capacity(tuple(words[2].values()),audit)
        compatible+=n
        obs+=hits
        if dom:
            dom_n+=n
            dom_hits+=hits
            support+=n*(pair>independent)
        for y,value in zip(expectations,(independent,pair,outer,independent if dom else 0),strict=True):
            y.append(n*value)
    denominator=half.observed(rows)[0][0]
    assert 0<=support<=dom_n<=compatible<=denominator
    assert 0<=dom_hits<=obs<=compatible
    return dict(slots=len(rows),compatible=compatible,denominator=denominator,observed=obs,dominant_observed=dom_hits,
                dominant_pairs=dom_n,active_pairs=support,expected=[round_terms(x) for x in expectations],
                stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def examine_page(rows,law,audit):
    split=parity.divide(rows,audit)
    identity=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest()
    context=dict(original_stock_sha=identity,original_slots=len(rows))
    if not split:
        return context | dict(status="INSUFFICIENT_PARITY_LINES")
    parts=[]
    for i,targets in enumerate(split):
        assert not {x.line for x in targets}&{x.line for x in split[1-i]}
        law.set_donors(split[1-i])
        parts.append(side(targets,law,audit))
    assert len(rows)==sum(p["slots"] for p in parts)
    return context | dict(status="SCORED",parts=parts)


def compare(pages,seed,audit):
    parts={g:[p for row in book.values() for p in row["parts"]] for g,book in pages.items()}
    denominators={g:sum(p["denominator"] for p in values) for g,values in parts.items()}
    outcomes={}
    for i,m in enumerate(MODELS):
        k="dominant_observed" if m=="DOMINANT_INDEPENDENT" else "observed"
        actual={g:float(Fraction(1000*sum(x[k] for x in ps),denominators[g])) for g,ps in parts.items()}
        estimate={g:1000*fsum(x["expected"][i] for x in ps)/denominators[g] for g,ps in parts.items()}
        delta={g:actual[g]-estimate[g] for g in actual}
        outcomes[m]=pairing.interval(delta,seed+i,audit,1) | dict(
            observed=fsum(actual.values())/len(actual),expected=fsum(estimate.values())/len(estimate))
    totals={key:sum(p[key] for ps in parts.values() for p in ps)
            for key in ("denominator","compatible","dominant_pairs","observed","dominant_observed")}
    return dict(results=outcomes,totals=totals)


def evaluate(raw,dfa,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for view in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[view].items()):
            g,f=r["group"],r["fold"]
            assert f==fold_of.setdefault(g,f)
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        views[view]={}
        for orientation in ORIENTATIONS:
            surface=opened.Surface(dfa,ALPHABET,orientation,audit,owned)
            ledger,omitted,fit={},{},{}
            for f in sorted(set(fold_of.values())):
                fitting=[rows for g,book in groups.items() if fold_of[g]!=f for rows in book.values()]
                law=local.PageMemory(fitting,surface)
                fit[f]=law.fit_classes(fitting,budget)
                checkpoint(dict(view=view,orientation=orientation,stage="FIXED_ONE_SLOT_LAW",fold=f,**fit[f]))
                for g,book in groups.items():
                    if fold_of[g]!=f:
                        continue
                    budget()
                    assessments={p:examine_page(rows,law,audit) for p,rows in book.items()}
                    yes={p:r for p,r in assessments.items() if r["status"]=="SCORED"}
                    no={p:r for p,r in assessments.items() if r["status"]!="SCORED"}
                    if yes:
                        ledger[g]=yes
                    if no:
                        omitted[g]=no
                    checkpoint(dict(view=view,orientation=orientation,stage="EXACT_RATE_CAPACITY",group=g,
                                    kept=len(yes),omitted=len(no)))
                opened.OpenHalf.law.cache_clear()
                opened.OpenHalf.novelty.cache_clear()
                opened.OpenHalf.recurrence.cache_clear()
                opened.OpenHalf.profile.cache_clear()
                surface.key.cache_clear()
            support={g:sum(p["active_pairs"] for row in ps.values() for p in row["parts"]) for g,ps in ledger.items()}
            count=sum(support.values())
            breadth=sum(x>0 for x in support.values())
            views[view][orientation]=dict(ledger=ledger,omitted=omitted,fit=fit,
                support=dict(pairs=count,groups=breadth,by_group=support,passes=count>=200 and breadth>=20))
            surface.inventory.cache_clear()
            surface.completions.cache_clear()
            surface.prefix_ends.cache_clear()
            surface.suffix_destinations.cache_clear()
    prefix="IDENTITY_PRESERVING_REPEAT_CAPACITY_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    dyad,latent=[],[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            panel=views[view][orientation]
            result=compare(panel["ledger"],1957000+100*vi+20*oi,audit)
            panel["comparison"]=result
            dyad.append(result["results"]["DYAD_CEILING"]["positive"])
            latent.append(result["results"]["LATENT_OUTER_CEILING"]["positive"])
    verdict="DYAD_AND_LATENT_SHORTAGE" if all(dyad+latent) else "LATENT_SHORTAGE" if all(latent) else "OPEN"
    return dict(outcome=prefix+verdict,views=views,source_policy_counts=policy)


def circle_witness(residual):
    total=sum(residual)
    begins=[Fraction(0),*accumulate(residual)]
    out=[]
    for lo,hi in zip(begins,begins[1:]):
        row=[]
        for a,b in zip(begins,begins[1:]):
            offsets=(Fraction(-1,2),Fraction(1,2))
            row.append(sum(max(Fraction(0),min(hi,b+d*total)-max(lo,a+d*total)) for d in offsets))
        out.append(row)
    assert all(out[i][j]==out[j][i] for i in range(len(out)) for j in range(len(out)))
    assert all(out[i][i]==0 and sum(out[i])==residual[i] for i in range(len(out)))
    return out


def qualify():
    earlier.qualify()
    w=tuple(Fraction(k,100) for k in (60,25,15))
    expected=(Fraction(89,200),Fraction(89,128),Fraction(89,200),True)
    for audit in (False,True):
        assert pair_capacity(w,audit)==expected
        for p in (w,(Fraction(1,3),)*3,(Fraction(4,5),Fraction(1,5)),(Fraction(1),)):
            baseline,pair,outer,_=pair_capacity(p,audit)
            assert baseline<=outer<=pair
            factor=pair/baseline
            residual=[u-factor*u*u for u in p]
            outside=circle_witness(residual)
            for i,row in enumerate(outside):
                assert sum(row)+factor*p[i]**2==p[i]
        base,pair,outer,_=pair_capacity((Fraction(4,5),Fraction(1,5)),audit)
        assert base==pair==outer


def fixture(out):
    path=out+"/invented.jsonl.gz"
    table={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(pairing.ALPHABET)}
    heads=("aab","bab","cab")
    tails=("aaa","aab","aac")
    with gzip.open(ROOT/path,"xb") as stream:
        for i,(row,split,folds) in enumerate(parity.fixture()):
            literal=row["locus_id"].rsplit(".",1)[0]
            order=list(range(3))*8
            pairing.rng_for("planted dominant site",i).shuffle(order)
            shift=sha256(literal.encode()).digest()[0]%3
            words=[heads[j]+tails[(j+shift)%3] for j in order]
            units=[["A"+table[c] for c in word] for word in words]
            spans=[[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(letters)] for letters in units]
            stream.write(encode(row | dict(tokens=words,units=units,spans=spans)))
    dfa=out+"/invented_dfa.json"
    base.write(dfa,control.toy_dfa([a+b for a in heads for b in tails],list("abc")))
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
        assert all(v["comparison"]["totals"]["dominant_pairs"]>0 for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["exact diagonal ceiling and constructive residual witness","binary, uniform and dominant three-form controls",
                "repeat-opportunity support and latent variance restriction","full-size independent invented phases"]))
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
