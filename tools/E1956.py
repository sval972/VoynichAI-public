"""Score the identity of observed repeats at identical one-slot marginals."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1955 as local

opened,pairing,half,parity = local.opened,local.pairing,local.half,local.parity
base,page,encode,markers = local.base,local.page,local.encode,local.markers
fixed_rule,control = local.fixed_rule,local.control
SOURCE,DFA = local.SOURCE,local.DFA
VIEWS,ORIENTATIONS,ALPHABET = local.VIEWS,local.ORIENTATIONS,local.ALPHABET
OUT="results/E1956"
REG="data/metadata/E1956_registration.json"
PROTOCOL="experiments/E1956_REPEAT_IDENTITY_PROTOCOL.md"
CODE="tools/E1956.py"
MODELS=("LOCAL_INDEPENDENT","LOCAL_SHARED","OTHER_INDEPENDENT","OTHER_SHARED","UNIFORM")


def conditional_identity(p):
    total=sum(x*x for x in p.values())
    return {b:x*x/total for b,x in p.items()},total


def score_cells(counts,other,near):
    # Models agree on the finite support and start with the same one-slot laws.
    assert other.keys()==near.keys() and counts.keys()<=near.keys()
    independent,local_mass=conditional_identity(near)
    broad_independent,broad_mass=conditional_identity(other)
    bits=[[] for _ in MODELS]
    for b,n in sorted(counts.items()):
        repeat_probs=(independent[b],near[b],broad_independent[b],other[b],Fraction(1,len(near)))
        for terms,p in zip(bits,repeat_probs,strict=True):
            terms.append(n*log2(p))
    return tuple(map(fsum,bits)),local_mass,broad_mass,len(set(near.values()))>1


def same_shape_hits(rows,orientation,audit):
    if audit:
        hits=Counter()
        for x,y in combinations(rows,2):
            if x.line!=y.line and x.word==y.word:
                hits[pairing.bridge.fragments(x,orientation)[1]]+=1
        return hits
    totals=Counter(pairing.bridge.fragments(x,orientation)[1] for x in rows)
    by_line=Counter((x.line,pairing.bridge.fragments(x,orientation)[1]) for x in rows)
    hits=Counter({b:half.choose(n) for b,n in totals.items()})
    for (_,b),n in by_line.items():
        hits[b]-=half.choose(n)
    return +hits


def part(rows,law,audit):
    shapes=defaultdict(list)
    for x in rows:
        w,r,_=x.cell
        if w>1 and x.word in law.known[0]:
            a,b=pairing.bridge.fragments(x,law.orientation)
            shapes[w,r,a].append(x)
    all_familiar=local.conditional.prior.observed_repeats(rows,law.known[0],audit)[0]
    bits=[[] for _ in MODELS]
    informative=0
    observed=0
    compatible=0
    distinct_items=0
    rates=[]
    for (w,r,a),slots in sorted(shapes.items()):
        lines=Counter(x.line for x in slots)
        n=half.choose(len(slots))-sum(half.choose(q) for q in lines.values())
        if not n:
            continue
        counts=same_shape_hits(slots,law.orientation,audit)
        laws,_,_=law.known_models(w,r,a)
        _,other,near=laws
        logs,p,q,active=score_cells(counts,other,near)
        observed+=counts.total()
        compatible+=n
        distinct_items+=len(counts)
        rates.append((float(n*p),float(n*q)))
        if active:
            informative+=counts.total()
        for terms,delta in zip(bits,logs,strict=True):
            terms.append(delta)
    assert 0<=informative<=observed<=all_familiar
    return dict(slots=len(rows),compatible_pairs=compatible,repeat_count=observed,familiar_repeats_all=all_familiar,
                informative=informative,cell_identity_count=distinct_items,
                expected_independent=[round(fsum(x[i] for x in rates),10) for i in range(2)],
                scores=[round(fsum(x),8) for x in bits],
                stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def page_result(rows,law,audit):
    split=parity.divide(rows,audit)
    identity=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest()
    if not split:
        return dict(status="INSUFFICIENT_PARITY_LINES",original_stock_sha=identity,original_slots=len(rows))
    parts=[]
    for i,target in enumerate(split):
        donor=split[1-i]
        assert not {x.line for x in target}&{x.line for x in donor}
        law.set_donors(donor)
        parts.append(part(target,law,audit))
    assert sum(x["slots"] for x in parts)==len(rows)
    return dict(status="SCORED",original_stock_sha=identity,original_slots=len(rows),parts=parts)


def compare(ledger,seed,audit):
    observed={g:sum(p["repeat_count"] for row in pages.values() for p in row["parts"]) for g,pages in ledger.items()}
    qualified={g for g,n in observed.items() if n}
    scores={}
    for j,(a,b) in enumerate(((1,0),(3,2),(1,4),(0,4),(0,2),(1,3))):
        d={g:fsum(p["scores"][a]-p["scores"][b] for row in pages.values() for p in row["parts"])/observed[g]
           for g,pages in ledger.items() if g in qualified}
        scores[MODELS[a]+"_OVER_"+MODELS[b]]=pairing.interval(d,seed+j,audit,.02)
    n=sum(observed.values())
    return dict(scores=scores,scored_groups=len(qualified),scored_pairs=n,
        local_independent_expected=fsum(p["expected_independent"][0]
                                       for pages in ledger.values() for row in pages.values() for p in row["parts"]),
        other_independent_expected=fsum(p["expected_independent"][1]
                                       for pages in ledger.values() for row in pages.values() for p in row["parts"]))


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
            ledger,omitted,fits={},{},{}
            for f in sorted(set(fold_of.values())):
                fitting=[rows for g,pages in groups.items() if fold_of[g]!=f for rows in pages.values()]
                law=local.PageMemory(fitting,surface)
                fits[f]=law.fit_classes(fitting,budget)
                checkpoint(dict(view=view,orientation=orientation,stage="REUSE_OFF_FOLD_PREFERENCES",fold=f,**fits[f]))
                for g,pages in groups.items():
                    if fold_of[g]!=f:
                        continue
                    budget()
                    panels={p:page_result(rows,law,audit) for p,rows in pages.items()}
                    keep={p:q for p,q in panels.items() if q["status"]=="SCORED"}
                    omit={p:q for p,q in panels.items() if q["status"]!="SCORED"}
                    if keep:
                        ledger[g]=keep
                    if omit:
                        omitted[g]=omit
                    checkpoint(dict(view=view,orientation=orientation,stage="HELD_REPEAT_IDENTITIES",group=g,
                                    eligible=len(keep),omitted=len(omit)))
                opened.OpenHalf.law.cache_clear()
                opened.OpenHalf.novelty.cache_clear()
                opened.OpenHalf.recurrence.cache_clear()
                opened.OpenHalf.profile.cache_clear()
                surface.key.cache_clear()
            support={g:sum(q["informative"] for p in ps.values() for q in p["parts"]) for g,ps in ledger.items()}
            count=sum(support.values())
            breadth=sum(x>0 for x in support.values())
            views[view][orientation]=dict(ledger=ledger,omitted=omitted,fit=fits,
                support=dict(pairs=count,groups=breadth,by_group=support,passes=count>=75 and breadth>=20))
            surface.inventory.cache_clear()
            surface.completions.cache_clear()
            surface.prefix_ends.cache_clear()
            surface.suffix_destinations.cache_clear()
    prefix="CONDITIONAL_REPEAT_IDENTITY_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    evidence=[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            p=views[view][orientation]
            p["comparison"]=compare(p["ledger"],1956000+100*vi+20*oi,audit)
            evidence.append(p["comparison"]["scores"]["LOCAL_SHARED_OVER_LOCAL_INDEPENDENT"])
    result="SHARED" if all(p["positive"] for p in evidence) else (
        "INDEPENDENT" if all(p["negative"] for p in evidence) else
        "EQUIVALENT" if all(p["equivalent"] for p in evidence) else "OPEN")
    return dict(outcome=prefix+result,views=views,source_policy_counts=policy)


def qualify():
    local.qualify()
    p={"a":Fraction(3,5),"b":Fraction(3,10),"c":Fraction(1,10)}
    q,total=conditional_identity(p)
    assert total==Fraction(46,100) and sum(q.values())==1
    assert q["a"]>p["a"] and q["c"]<p["c"]
    assert all(sum(x*y for j,y in p.items())==x for i,x in p.items())
    for audit in (False,True):
        a,_,_,varies=score_cells(Counter({"a":1}),p,p)
        c,*_=score_cells(Counter({"c":1}),p,p)
        assert a[0]>a[1] and c[0]<c[1] and varies
        words=[x for line,items in (("p.1",["aaaa","aaab","aaab"]),("p.3",["aaab","aaab"]))
                for x in half.span(line,items)]
        assert same_shape_hits(words,"HEAD_FIXED",audit)==Counter({"ab":4})


def fixture(out):
    return local.fixture(out)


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
        assert all(v["comparison"]["scores"]["LOCAL_SHARED_OVER_LOCAL_INDEPENDENT"]["negative"] for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["exact conditional squared and first-power distributions","invented common and uncommon repeat identities",
                "different-line multiplicities and complete held shape","full-size independent invented phases"]))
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
