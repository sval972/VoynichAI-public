"""Exact upper bound on literal sign supply across coherent alternate line readings."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2181 as sources

floor,redraw=sources.floor,sources.redraw
SOURCE,VIEWS,HARD_SECONDS=floor.SOURCE,floor.VIEWS,floor.HARD_SECONDS
base,page,encode,markers=floor.base,floor.page,floor.encode,floor.markers
OUT="results/E2182"
REG="data/metadata/E2182_registration.json"
PROTOCOL="experiments/E2182_LITERAL_DONOR_CEILING_PROTOCOL.md"
CODE="tools/E2182.py"
PANELS=floor.PANELS
FIELDS=("VARIANTS","MIDDLE","EITHER")
LIMITS={"ALL":(1000,40,14,20,10),"WITHIN_LINE":(400,25,10,12,8)}


def availability(a,b,c,audit):
    if redraw.shape(a)!=redraw.shape(c) or redraw.shape(a)==redraw.shape(b):
        return (0,0,0)
    j=redraw.change_site(a,c,audit)
    if j is None:
        return (0,0,0)
    s=c[j]
    return (1,int(s in b),int(s in a or s in b))


def page_factors(rows,alternate,audit,budget):
    keys=sorted({(r["source_line_start"],r["locus"]) for r in rows})
    ordinal={k:i for i,k in enumerate(keys)}
    changed={ordinal[r["source_line_start"],r["locus"]] for r in rows
             if r["word"]!=alternate[r["page"],r["locus"],r["i"]]}
    windows=Counter()
    shaped=[]
    for triple in floor.combinations_at_page(rows,audit):
        ids=[ordinal[r["source_line_start"],r["locus"]] for r in triple]
        within=len(set(ids))==1
        factors=tuple(sorted(set(ids)&changed))
        pairs=[(r["word"],alternate[r["page"],r["locus"],r["i"]]) for r in triple]
        columns=[]
        for choice in product((0,1),repeat=len(factors)):
            selected=dict(zip(factors,choice,strict=True))
            vals=[x[selected.get(k,0)] for x,k in zip(pairs,ids,strict=True)]
            triple_values=availability(*vals,audit)
            columns.append((*triple_values,*(triple_values if within else (0,0,0))))
        signature=[[(r["locus"],r["i"]) for r in triple],triple[0]["role"],ids]
        shaped.append((signature,floor.Factor(factors,tuple(columns)),within))
        windows["ALL"]+=1
        windows["WITHIN_LINE"]+=within
        if windows["ALL"]%128==0:
            budget()
    shaped.sort(key=lambda x:x[0])
    factors=[f for _,f,_ in shaped]
    (low,high),_=floor.bounds(factors,6,reverse=audit)
    caps=[floor.frontier_width(factors,flag) for flag in (False,True)]
    active={p:len({x for _,f,w in shaped if p=="ALL" or w for x in f.lines}) for p in PANELS}
    return factors,dict(windows=dict(windows),variables=active,frontier=caps,
        minima=low,maxima=high,
        original=floor.corner(factors,6,0),alternate=floor.corner(factors,6,1),
        identity_sha256=sha256(encode([k for k,_,_ in shaped])).hexdigest(),
        factors=[[list(f.lines),f.scores,w] for _,f,w in shaped])


def peak(graphs,offset,k,q,audit,budget):
    total=0
    for graph in graphs:
        terms=[floor.Factor(f.lines,tuple((q.denominator*row[k]-q.numerator*row[offset],)
                                        for row in f.scores)) for f in graph]
        (_,hi),_=floor.bounds(terms,1,reverse=audit)
        total+=hi[0]
        budget()
    return total


def exact_upper(graphs,offset,k,minimum,maximum,audit,budget):
    if minimum==0:
        return None
    assert 0<minimum<=maximum
    # Distinct rational shares with denominator at most maximum differ by at least 1/maximum^2.
    grid=maximum**2+1
    lo,hi=0,grid
    while hi-lo>1:
        mid=(lo+hi)//2
        val=peak(graphs,offset,k,Fraction(mid,grid),audit,budget)
        if val>=0:
            lo=mid
        else:
            hi=mid
    optimum=Fraction(lo+hi,2*grid).limit_denominator(maximum)
    assert Fraction(lo,grid)<=optimum<=Fraction(hi,grid)
    assert peak(graphs,offset,k,optimum,audit,budget)==0
    return (optimum.numerator,optimum.denominator)


def summarize(book,graphs,panel,audit,budget):
    off=3*PANELS.index(panel)
    pages=[z for p in book.values() for z in p.values()]
    window_count=sum(p["windows"].get(panel,0) for p in pages)
    variants=sum(p["minima"][off] for p in pages)
    groups=sum(sum(z["minima"][off] for z in p.values())>0 for p in book.values())
    changes=sum(p["variables"][panel] for p in pages)
    changed_groups=sum(any(z["variables"][panel] for z in p.values()) for p in book.values())
    supports=(window_count,variants,groups,changes,changed_groups)
    ok=all(a>=b for a,b in zip(supports,LIMITS[panel],strict=True))
    max_variants=sum(p["maxima"][off] for p in pages)
    raw={c:{k:sum(p[c][off+j] for p in pages) for j,k in enumerate(FIELDS)}
         for c in ("original","alternate")}
    bounds={}
    for j,k in enumerate(FIELDS[1:],1):
        ratio=exact_upper(graphs,off,off+j,variants,max_variants,audit,budget)
        threshold=peak(graphs,off,off+j,Fraction(1,2),audit,budget)
        assert ratio is None or (Fraction(*ratio)<Fraction(1,2))==(threshold<0)
        bounds[k]=dict(max_share=ratio,integer_majority_objective=threshold,
                       separately_max_compatible=sum(x["maxima"][off+j] for x in pages))
    return dict(support=dict(windows=window_count,minimum_variants=variants,maximum_variants=max_variants,
                             groups_with_variants=groups,changed_lines=changes,changed_groups=changed_groups,
                             passes=ok),
                corners=raw,bounds=bounds)


def verdict(views):
    cards=[v["panels"]["ALL"] for v in views.values()]
    if any(not p["support"]["passes"] for p in cards):
        return "UNASSESSABLE_PRIMARY"
    if all(p["bounds"]["EITHER"]["integer_majority_objective"]<0 for p in cards):
        return "LITERAL_TWO_WORD_MAJORITY_EXCLUDED"
    return "MAJORITY_NOT_JOINTLY_EXCLUDED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    assert floor.grouped.prior.whole.prior.prefix.role.__module__=="tools.E1711"
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original=floor.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for i,v in enumerate(VIEWS):
        rows=original[v]
        assert len(rows)==(5000,12676)[i]
        alternate,counts,proof=floor.alternatives(rows,original[VIEWS[1-i]],audit,budget)
        groups=defaultdict(lambda:defaultdict(list))
        for r in rows:
            groups[r["group"]][r["page"]].append(r)
        book={}
        graphs=[]
        for g,pages in sorted(groups.items()):
            book[g]={}
            for p,rs in sorted(pages.items()):
                graph,entry=page_factors(rs,alternate,audit,budget)
                graphs.append(graph)
                book[g][p]=entry
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(pages)))
        panels={p:summarize(book,graphs,p,audit,budget) for p in PANELS}
        if not owned:
            raw_counts=panels["ALL"]["corners"]["original"]
            assert tuple(raw_counts[k] for k in FIELDS)==((64,15,15),(170,42,48))[i]
            assert panels["ALL"]["support"]["windows"]==(4514,12121)[i]
            assert panels["WITHIN_LINE"]["corners"]["original"]["MIDDLE"]==(9,19)[i]
        views[v]=dict(words=len(rows),alignment=dict(counts=counts,identity_sha256=proof),
                      panels=panels,ledger=book)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from random import Random

    assert availability("aibd","fcght","aicd",False)==(1,1,1)
    assert availability("aibd","fghtu","aicd",True)==(1,0,0)
    assert availability("aicd","fghtu","aicb",False)==(1,0,0)
    assert availability("aabd","fghtu","abbd",True)==(1,0,1)
    rng=Random(2182)
    for n in range(1,8):
        for rep in range(12):
            material=[]
            books=[]
            for length in (n,max(1,n-2)):
                graph=[floor.Factor((),((2,0,1),))]
                for j in range(10):
                    ids=tuple(sorted(rng.sample(range(length),rng.randrange(1,min(length,3)+1))))
                    values=[]
                    for _ in range(2**len(ids)):
                        event=rng.randrange(2)
                        either=rng.randrange(event+1)
                        middle=rng.randrange(either+1)
                        values.append((event,middle,either))
                    graph.append(floor.Factor(ids,tuple(values)))
                material.append(graph)
                totals=[]
                for selection in product((0,1),repeat=length):
                    records=[]
                    for factor in graph:
                        index=0
                        for i in factor.lines:
                            index=2*index+selection[i]
                        records.append(factor.scores[index])
                    totals.append(tuple(sum(c) for c in zip(*records,strict=True)))
                books.append(totals)
            pairs=[tuple(x+y for x,y in zip(a,b,strict=True)) for a,b in product(*books)]
            lo,hi=min(z[0] for z in pairs),max(z[0] for z in pairs)
            for audit in (False,True):
                for k in (1,2):
                    expected=max(Fraction(p[k],p[0]) for p in pairs)
                    actual=exact_upper(material,0,k,lo,hi,audit,lambda:None)
                    assert Fraction(*actual)==expected
    assert exact_upper([[]],0,1,0,0,False,lambda:None) is None


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak >= 768*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def owned():
    folder=OUT+"/owned/"+str(time.time_ns())
    base.write(folder+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        qualify()
        p=folder+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in sources.exact.fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,folder,False,"0"*40,True)
        floor.verify_producer_receipt(folder,"0"*40,p)
        receipt=run_once(p,digest,split,folds,folder,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        z=base.readgz(folder+"/producer.json.gz")
        assert all(v["panels"]["ALL"]["support"]["passes"] for v in z["views"].values())
        assert all(v["panels"]["ALL"]["bounds"]["EITHER"]["max_share"] is not None
                   and v["panels"]["ALL"]["support"]["changed_lines"]>20 for v in z["views"].values())
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=[
        "exact Fraction recovery against exhaustive two-page graphs",
        "whole-line matching and fixed roles in both complete owned source paths",
        "separate denominators, alternative corner and literal majority proof"]))
    print(folder+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        floor.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
