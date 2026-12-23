"""Test dependence-invariant mode balance at fixed open word probabilities."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1957 as previous

earlier,local,opened,pairing,half,parity = (
    previous.earlier,previous.local,previous.opened,previous.pairing,previous.half,previous.parity)
base,page,encode,markers = previous.base,previous.page,previous.encode,previous.markers
fixed_rule,control = previous.fixed_rule,previous.control
SOURCE,DFA = previous.SOURCE,previous.DFA
VIEWS,ORIENTATIONS,ALPHABET = previous.VIEWS,previous.ORIENTATIONS,previous.ALPHABET
OUT="results/E1958"
REG="data/metadata/E1958_registration.json"
PROTOCOL="experiments/E1958_DEPENDENCE_INVARIANT_MODE_BALANCE_PROTOCOL.md"
CODE="tools/E1958.py"
STRATA=("TWO_FORMS","ALL_MULTIFORM")
MARGIN=20


def projection(labeled,audit):
    lines=Counter(line for line,_ in labeled)
    opportunities=half.choose(len(labeled))-sum(half.choose(n) for n in lines.values())
    if audit:
        both=[0,0]
        for (l,x),(other,y) in combinations(labeled,2):
            if l!=other and x==y:
                both[x]+=1
        column=sum(len(labeled)-lines[line] for line,label in labeled if label)
        assert both[1]-both[0]==column-opportunities
        return opportunities,both[1],both[0]
    counts=[Counter(),Counter()]
    for line,label in labeled:
        counts[label][line]+=1
    totals=[half.choose(h.total())-sum(half.choose(n) for n in h.values()) for h in counts]
    return opportunities,totals[1],totals[0]


def side(rows,law,audit):
    cells=defaultdict(list)
    for x in rows:
        width,role,_=x.cell
        if width>1 and x.word in law.known[0]:
            a,b=pairing.bridge.fragments(x,law.orientation)
            cells[width,role,a].append((x,b))
    eligible=exact=0
    packets=[[],[]]
    for (w,r,a),samples in sorted(cells.items()):
        one=[x for x,_ in samples]
        line_counts=Counter(x.line for x in one)
        count=half.choose(len(one))-sum(half.choose(v) for v in line_counts.values())
        if not count:
            continue
        eligible+=count
        hits=earlier.same_shape_hits(one,law.orientation,audit).total()
        exact+=hits
        predictors,_,_=law.known_models(w,r,a)
        p=predictors[2]
        if len(p)<2:
            continue
        leader=max(sorted(p),key=p.__getitem__)
        z=p[leader]
        n,top,rest=projection([(x.line,b==leader) for x,b in samples],audit)
        assert count==n and 0<=top+rest<=n
        moments=(n,top,rest,float(n*(2*z-1)),float(n*z*z),float(n*(1-z)**2))
        packets[1].append(moments)
        if len(p)==2:
            assert top+rest==hits
            packets[0].append(moments)
    complete=[]
    for frames in packets:
        actual=[sum(q[i] for q in frames) for i in range(3)]
        expected=[round(fsum(q[i] for q in frames),10) for i in range(3,6)]
        complete.append(dict(pairs=actual[0],top_top=actual[1],rest_rest=actual[2],
                             expected_signed=expected[0],independent_diagonal=expected[1:]))
    return dict(counts=complete,slots=len(rows),compatible=eligible,observed=exact,
        denominator=half.observed(rows)[0][0],
        stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def page_result(rows,law,audit):
    split=parity.divide(rows,audit)
    original=dict(original_stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest(),
                  original_slots=len(rows))
    if not split:
        return original | dict(status="INSUFFICIENT_PARITY_LINES")
    parts=[]
    for i,target in enumerate(split):
        donors=split[1-i]
        assert not {x.line for x in target}&{x.line for x in donors}
        law.set_donors(donors)
        parts.append(side(target,law,audit))
    assert sum(x["slots"] for x in parts)==len(rows)
    return original | dict(status="SCORED",parts=parts)


def compare(ledger,seed,audit):
    frames={g:[p for page in book.values() for p in page["parts"]] for g,book in ledger.items()}
    summary={}
    for idx,name in enumerate(STRATA):
        cohort={g:[r["counts"][idx] for r in parts] for g,parts in frames.items()}
        n={g:sum(x["pairs"] for x in ps) for g,ps in cohort.items()}
        observed={g:1000*sum(x["top_top"]-x["rest_rest"] for x in ps)/n[g] for g,ps in cohort.items() if n[g]}
        predicted={g:1000*fsum(x["expected_signed"] for x in ps)/n[g] for g,ps in cohort.items() if n[g]}
        expect=pairing.interval({g:y-predicted[g] for g,y in observed.items()},seed+idx,audit,MARGIN)
        diagnostics=[]
        for k,c in enumerate(("top_top","rest_rest")):
            delta={g:1000*(sum(x[c] for x in ps)-fsum(x["independent_diagonal"][k] for x in ps))/n[g]
                   for g,ps in cohort.items() if n[g]}
            diagnostics.append(fsum(delta.values())/len(delta))
        summary[name]=expect | dict(observed=fsum(observed.values())/len(observed),
            expected=fsum(predicted.values())/len(predicted),pairs=sum(n.values()),groups=len(observed),
            independent_diagonal_gaps=diagnostics)
    return summary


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
                checkpoint(dict(view=view,orientation=orientation,stage="UNCHANGED_ONE_SLOT_FIT",fold=f,**fit[f]))
                for g,book in groups.items():
                    if fold_of[g]!=f:
                        continue
                    budget()
                    cases={p:page_result(rows,law,audit) for p,rows in book.items()}
                    yes={p:x for p,x in cases.items() if x["status"]=="SCORED"}
                    no={p:x for p,x in cases.items() if x["status"]!="SCORED"}
                    if yes:
                        ledger[g]=yes
                    if no:
                        omitted[g]=no
                    checkpoint(dict(view=view,orientation=orientation,stage="PAIR_MARGINAL_PROJECTION",group=g,
                                    held=len(yes),omitted=len(no)))
                opened.OpenHalf.law.cache_clear()
                opened.OpenHalf.novelty.cache_clear()
                opened.OpenHalf.recurrence.cache_clear()
                opened.OpenHalf.profile.cache_clear()
                surface.key.cache_clear()
            support={g:sum(x["counts"][0]["pairs"] for p in book.values() for x in p["parts"])
                     for g,book in ledger.items()}
            n=sum(support.values())
            ng=sum(x>0 for x in support.values())
            views[view][orientation]=dict(ledger=ledger,omitted=omitted,fit=fit,
                support=dict(pairs=n,groups=ng,by_group=support,passes=n>=200 and ng>=20))
            surface.inventory.cache_clear()
            surface.completions.cache_clear()
            surface.prefix_ends.cache_clear()
            surface.suffix_destinations.cache_clear()
    prefix="DEPENDENCE_INVARIANT_MODE_BALANCE_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    checks=[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            p=views[view][orientation]
            p["comparison"]=compare(p["ledger"],1958000+100*vi+20*oi,audit)
            checks.append(p["comparison"]["TWO_FORMS"])
    verdict=("LOW_MODE_MASS" if all(x["positive"] for x in checks) else
              "HIGH_MODE_MASS" if all(x["negative"] for x in checks) else
              "EQUIVALENT" if all(x["equivalent"] for x in checks) else "OPEN")
    return dict(outcome=prefix+verdict,views=views,source_policy_counts=policy)


def qualify():
    previous.qualify()
    labels=[("a",1),("a",1),("b",1),("b",0),("c",0),("c",0)]
    for audit in (False,True):
        assert projection(labels,audit)==(12,2,2)
        assert projection([("a",1),("b",1),("c",1),("d",0)],audit)==(6,3,0)
    p=Fraction(3,4)
    for diag in (Fraction(1,2),p*p,Fraction(7,10),p):
        off=p-diag
        lower=1-2*p+diag
        assert min(diag,off,lower)>=0 and diag-lower==2*p-1
        assert diag+off==p and lower+off==1-p


def fixture(out):
    path=out+"/invented.jsonl.gz"
    table={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(pairing.ALPHABET)}
    heads=("aab","bab")
    tails=("aaa","aab")
    with gzip.open(ROOT/path,"xb") as stream:
        for i,(row,split,folds) in enumerate(parity.fixture()):
            literal=row["locus_id"].rsplit(".",1)[0]
            shift=sha256(literal.encode()).digest()[0]%2
            pattern=list(range(2))*8
            pairing.rng_for("planted two word alternatives",i).shuffle(pattern)
            words=[heads[j]+tails[(j+shift)%2] for j in pattern]
            units=[["A"+table[c] for c in w] for w in words]
            spans=[[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(v)] for v in units]
            stream.write(encode(row | dict(tokens=words,units=units,spans=spans)))
    dfa=out+"/invented_dfa.json"
    base.write(dfa,control.toy_dfa([a+b for a in heads for b in tails],list("ab")))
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
        assert all(v["comparison"]["TWO_FORMS"]["pairs"]>0 for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["binary balance survives arbitrary symmetric dependence","physical pair and individual exposure-weight counts",
                "planted exact two-form supports and unchanged page frame","full-size independent invented phases"]))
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
