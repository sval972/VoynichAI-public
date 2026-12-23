"""Compare literal projection of replacement-only sites across unit maps."""
from collections import Counter, defaultdict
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
from tools import E2037 as prior, E2039 as historical

spans,bridge,base,page,encode=prior.spans,prior.bridge,prior.base,prior.page,prior.encode
marks,ref,roles=prior.markers,prior.ref,prior.roles
SOURCE,VIEWS=prior.SOURCE,prior.VIEWS
OUT="results/E2040"
REG="data/metadata/E2040_registration.json"
PROTOCOL="experiments/E2040_REPLACEMENT_SPAN_AGREEMENT_PROTOCOL.md"
CODE="tools/E2040.py"
HARD_SECONDS=360
CLASSES=("EXACT","CANONICAL_CONTAINS","TYPED_CONTAINS","OVERLAPS","DISJOINT")


def parse(raw, split, folds, audit, budget, owned):
    conversion=marks.edits.projection
    views={v:defaultdict(lambda:defaultdict(list)) for v in VIEWS}
    books={v:dict(units={},offsets={},inverse={},seen=set()) for v in VIEWS}
    policies=Counter()
    tallies={v:Counter() for v in VIEWS}
    for blob in raw.splitlines():
        if not blob.strip():
            continue
        budget()
        row=json.loads(blob)
        source=row["source"]
        assert (row["alphabet"],row["source_sha256"])==conversion.SOURCE_INFO[source]
        declared,policy=row["view"].split("|")
        assert declared==source and policy in conversion.POLICIES
        locus,group,fold=(row[k] for k in ("locus_id","folio_group","fold"))
        assert row["split"]=="train" and split[group]["split"]=="train" and fold==folds[group]
        policies[row["view"]]+=1
        if policy!="strict-v1":
            continue
        v=source+"_EVA"
        p=locus.rsplit(".",1)[0]
        data=books[v]
        assert p in split[group]["pages"] and locus not in data["seen"]
        data["seen"].add(locus)
        assert row["span_coordinates"]=="policy-normalized token codepoint offsets"
        assert 0<row["source_line_start"]<=row["source_line_end"]
        words,units,coordinates=(row[k] for k in ("tokens","units","spans"))
        assert len(words)==len(units)==len(coordinates) and len(words)>=3
        bridge.remember(zip(words,units,strict=True),data["units"],data["inverse"])
        for w,u,s in zip(words,units,coordinates,strict=True):
            conversion.unit_count(w,u,s,audit)
            offsets=tuple((x["start"],x["end"]) for x in s)
            assert offsets==data["offsets"].setdefault(w,offsets)
        views[v][group][p].extend(ref.half.span(locus,words))
        tallies[v]["lines"]+=1
        tallies[v]["words"]+=len(words)
    if not owned:
        assert policies==marks.edits.POLICY_COUNTS
        for v,n,k,j in (("ZL_EVA",682,5682,43),("IT_EVA",1575,14251,45)):
            assert (tallies[v]["lines"],tallies[v]["words"],len(views[v]))==(n,k,j)
    return views,books,dict(sorted(policies.items()))


def pair_key(a,b,ra,rb):
    return (a,b,ra,rb) if a<b else (b,a,rb,ra)


def projected(short,longer,site,offsets,audit):
    one,two=offsets[short],offsets[longer]
    x,t=one[site],two[site:site+2]
    assert len(t)==2 and t[0][1]==t[1][0]
    y=(t[0][0],t[1][1]) if not audit else (min(i[0] for i in t),max(i[1] for i in t))
    return (x,y) if short<longer else (y,x)


def classify(typed,canon,audit):
    if typed==canon:
        return "EXACT"
    if audit:
        a,b=([set(range(*r)) for r in item] for item in (typed,canon))
        if any(not (x&y) for x,y in zip(a,b,strict=True)):
            return "DISJOINT"
        if all(x<=y for x,y in zip(a,b,strict=True)):
            return "CANONICAL_CONTAINS"
        if all(y<=x for x,y in zip(a,b,strict=True)):
            return "TYPED_CONTAINS"
        return "OVERLAPS"
    zipped=list(zip(typed,canon,strict=True))
    if any(max(a[0],b[0])>=min(a[1],b[1]) for a,b in zipped):
        return "DISJOINT"
    if all(b[0]<=a[0] and a[1]<=b[1] for a,b in zipped):
        return "CANONICAL_CONTAINS"
    if all(a[0]<=b[0] and b[1]<=a[1] for a,b in zipped):
        return "TYPED_CONTAINS"
    return "OVERLAPS"


def graph_book(graph, units, spans_, audit):
    directed=defaultdict(dict)
    coords={}
    for a,b in graph.edges[-1]:
        short,longer=(a,b) if len(units[a])<len(units[b]) else (b,a)
        sites=historical.indices(units[short],units[longer],audit)
        assert len(sites)==1
        assert not historical.prior.deletions(units[short],units[longer],audit)
        pair=tuple(sorted((short,longer)))
        directed[short][longer]=True
        coords[pair]=(short==pair[0],projected(short,longer,sites[0],spans_,audit))
    return directed,coords


def part(rows, graphs, coords, audit):
    t,te=prior.count_pairs(rows,graphs["TYPED"],audit)
    c,ce=prior.count_pairs(rows,graphs["CANONICAL"],audit)
    assert t==c
    source,canonical=({pair_key(*k):n for k,n in edges.items()} for edges in (te,ce))
    assert sum(source.values())==te.total() and sum(canonical.values())==ce.total()
    steps=Counter()
    reverse=0
    for k in source.keys() | canonical.keys():
        n,m=source.get(k,0),canonical.get(k,0)
        if not n:
            steps["CANONICAL_ONLY"]+=m
        elif not m:
            steps["TYPED_ONLY"]+=n
        else:
            assert m==n
            original,typed=coords["TYPED"][k[:2]]
            mapped,canonical_span=coords["CANONICAL"][k[:2]]
            label=classify(typed,canonical_span,audit)
            steps[label]+=n
            if original!=mapped:
                assert label!="EXACT"
                reverse+=n
    assert sum(steps.values())<=t
    assert reverse<=sum(steps[k] for k in CLASSES if k!="EXACT")
    return dict(pairs=t,typed=te.total(),canonical=ce.total(),classes=dict(steps),reverse=reverse)


def summarize(ledger, seed, audit):
    groups={}
    for g,data in ledger.items():
        parts=[p for sheet in data.values() for p in sheet]
        counts=sum((Counter(p["classes"]) for p in parts),Counter())
        groups[g]=dict(classes=dict(counts),pairs=sum(p["pairs"] for p in parts),
                       shared=sum(counts[k] for k in CLASSES),reverse=sum(z["reverse"] for z in parts),
                       typed=sum(z["typed"] for z in parts),canonical=sum(z["canonical"] for z in parts))
    common={g:x for g,x in groups.items() if x["shared"]}
    all_=sum((Counter(p["classes"]) for p in groups.values()),Counter())
    n=sum(p["shared"] for p in common.values())
    support=dict(shared=n,groups=len(common),exact=all_["EXACT"])
    support["passes"]=n>=100 and len(common)>=20
    summary=dict(groups=groups,classes=dict(all_),support=support,status="UNASSESSABLE",
        typed=sum(x["typed"] for x in groups.values()),canonical=sum(x["canonical"] for x in groups.values()),
        pairs=sum(x["pairs"] for x in groups.values()),reverse=sum(x["reverse"] for x in groups.values()))
    if support["passes"]:
        d={g:[Fraction(p["classes"].get("EXACT",0),p["shared"])-Fraction(1,2)]*2 for g,p in common.items()}
        e=roles.statistic(d,seed,audit,0)
        status="EXACT_MAJORITY" if e["positive"] else "DIFFERENT_MAJORITY" if e["negative"] else "OPEN"
        summary.update(status=status,half_centered=e)
    return summary


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    pages,books,policies=parse(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        book=books[v]
        units=book["units"]
        letter={w:tuple(w) for w in units}
        text_offsets={w:tuple((i,i+1) for i in range(len(w))) for w in units}
        alphabet={a:chr(0xe000+i) for i,a in enumerate(sorted({c for w in units.values() for c in w}))}
        ledger,folds_log={},{}
        for f in sorted({folds[g] for g in pages[v]}):
            vocab=sorted({r.word for g,b in pages[v].items() if folds[g]!=f for row in b.values() for r in row})
            old,fig=bridge.graph_pair(vocab,units,alphabet,audit)
            projections={}
            for m,books_,offsets in (("TYPED",letter,text_offsets),("CANONICAL",units,book["offsets"])):
                rule=spans.new_graph(old[m],vocab,books_,audit,budget)
                projections[m]=graph_book(rule,books_,offsets,audit)
            indexes={m:d for m,(d,_) in projections.items()}
            coords={m:t for m,(_,t) in projections.items()}
            folds_log[str(f)]=fig|dict(edges={m:len(d) for m,d in coords.items()})
            checkpoint(dict(stage="FOLD_GRAPHS",view=v,fold=f,types=len(vocab)))
            familiar=set(vocab)
            for g,book_ in sorted(pages[v].items()):
                if folds[g]!=f:
                    continue
                target=ledger[g]={}
                for p,row in book_.items():
                    frame=ref.parity.divide(row,audit)
                    target[p]=[part([r for r in half if r.word in familiar],indexes,coords,audit) for half in frame]
                    budget()
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,fold=f,pages=len(book_)))
        result=summarize(ledger,2040000+100*vi,audit)
        if not owned:
            want=prior.ANCHORS[vi]
            assert (result["pairs"],result["typed"],result["canonical"])==(want[0][0],want[0][1],want[1][1])
        views[v]=result|dict(ledger=ledger,folds=folds_log,
                 span_digest=sha256(encode(sorted(book["offsets"].items()))).hexdigest())
    sts={v["status"] for v in views.values()}
    if "UNASSESSABLE" in sts:
        outcome="UNASSESSABLE"
    elif len(sts)==1:
        outcome=next(iter(sts))
    else:
        outcome="OPEN"
    return dict(outcome=outcome,views=views,source_policy_counts=policies,protected_access=False)


def qualify():
    short,longer="pax","pcbx"
    literal={short:tuple(short),longer:tuple(longer)}
    one={w:tuple((i,i+1) for i in range(len(w))) for w in literal}
    canon={short:("P","X"),longer:("C","B","X")}
    offsets={short:((0,2),(2,3)),longer:((0,2),(2,3),(3,4))}
    graph=bridge.graph_from(((),(),[(short,longer)]))
    fit_shape=((1,2),(1,3))
    expected={
        "EXACT":fit_shape,
        "CANONICAL_CONTAINS":((0,2),(0,3)),
        "TYPED_CONTAINS":((1,2),(1,2)),
        "OVERLAPS":((1,3),(2,4)),
        "DISJOINT":((2,4),(1,3)),
    }
    slots=[r for i,row in enumerate(((short,"zz",longer),(longer,short,"zz")))
           for r in ref.half.span(f"owned.{i+1}",row)]
    for audit in (False,True):
        t,c=graph_book(graph,literal,one,audit),graph_book(graph,canon,offsets,audit)
        assert t[1][short,longer]==(True,fit_shape)
        assert c[1][short,longer]==(True,expected["CANONICAL_CONTAINS"])
        for state,shape in expected.items():
            assert classify(fit_shape,shape,audit)==state
        assert pair_key(longer,short,2,0)==(short,longer,0,2)
        both=part(slots,{"TYPED":t[0],"CANONICAL":c[0]},
                  {"TYPED":t[1],"CANONICAL":c[1]},audit)
        assert both==dict(pairs=6,typed=1,canonical=1,classes={"CANONICAL_CONTAINS":1},reverse=0)
        typed_only=part(slots,{"TYPED":t[0],"CANONICAL":{}},
                        {"TYPED":t[1],"CANONICAL":{}},audit)
        assert typed_only==dict(pairs=6,typed=1,canonical=0,classes={"TYPED_ONLY":1},reverse=0)
        assert summarize({},2040000,audit)["status"]=="UNASSESSABLE"


def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 764 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = marks.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 8 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in prior.fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["outcome"]=="EXACT_MAJORITY"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["independent exact, nested, overlapping, disjoint intervals and one-map-only classification","role-aligned actual pairs and complete recorded spans",
                                "real producer receipt and decision branches","two full invented source and finalization paths"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    split, folds = marks.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
