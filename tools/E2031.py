"""Test replacement-only recurrence before and after removing line openings."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2029 as base_study

spans, bridge, base, page, encode = (base_study.spans, base_study.bridge, base_study.base,
                                   base_study.page, base_study.encode)
ref, markers, roles = base_study.ref, base_study.markers, base_study.roles
SOURCE, VIEWS, Q, MAPS = base_study.SOURCE, base_study.VIEWS, base_study.Q, base_study.MAPS
AREA = Q*Q
OUT = "results/E2031"
REG = "data/metadata/E2031_registration.json"
PROTOCOL = "experiments/E2031_NONINITIAL_REPLACEMENT_PROTOCOL.md"
CODE = "tools/E2031.py"
HARD_SECONDS = 720
SCOPES = ("ALL","NONINITIAL")


def subset(graph, allowed, audit):
    if audit:
        edges=[{(a,b) for a in allowed for b in adj.get(a,()) if b in allowed}
               for adj in graph.neighbors]
        filtered=[[(a,b) for a,b in group if (a,b) in valid and (b,a) in valid]
                  for group,valid in zip(graph.edges,edges,strict=True)]
        assert all(len(group)*2==len(valid) for group,valid in zip(filtered,edges,strict=True))
    else:
        filtered=[[(a,b) for a,b in group if a in allowed and b in allowed] for group in graph.edges]
    return bridge.graph_from(filtered)


def observe(target,donor,fit,graphs,audit,budget,tail):
    by_map={k:spans.cross_counts(target,g,audit) for k,g in graphs.items()}
    n=sum(c[0] for c in by_map[MAPS[0]].values())
    output=dict(words=len(target),donors=len(donor),pairs=n,forms={},
                roster_sha=sha256(encode([[(x.line,x.index,x.cell[1]) for x in s] for s in (target,donor)])).hexdigest())
    if tail:
        assert all(x.cell[1]!=0 and x.index>0 for x in (*target,*donor))
    assert {k:res[:2] for k,res in by_map[MAPS[0]].items()}=={k:res[:2] for k,res in by_map[MAPS[1]].items()}
    if not n:
        return output
    rr=sorted({r.cell[1] for r in target})
    prob=ref.local_profiles(donor,fit,rr,audit)
    packed={r:bridge.bound.fitpack.integer_law(p,audit) for r,p in prob.items()}
    output["marginal_sha"]=sha256(encode([(r,sorted(v.items())) for r,v in sorted(packed.items())])).hexdigest()
    for m,graph in graphs.items():
        cells=[]
        for (a,b),(n,*obs) in by_map[m].items():
            if tail:
                assert (a,b)==(1,2)
            chance=bridge.reference.event_masses(packed[a],packed[b],graph,audit)
            cells.append(dict(roles=[a,b],pairs=n,counts=obs,product=chance))
        output["forms"][m]=dict(cells=cells,counts=[sum(c["counts"][i] for c in cells) for i in range(4)],
                                 iid=sum(c["pairs"]*c["product"][-1] for c in cells))
        budget()
    return output


def admit(slice_,fit,tail):
    return [r for r in slice_ if r.word in fit.familiar and (not tail or r.cell[1]!=0)]


def grade(ledger,name,label,seed,audit):
    results={}
    for g,book in ledger.items():
        active=[p[name] for q in book.values() for p in q["parts"] if p[name]["pairs"]]
        denom=sum(p["pairs"] for p in active)
        if denom:
            forms=[p["forms"][label] for p in active]
            results[g]=dict(pairs=denom,parts=len(active),words=sum(p["words"] for p in active),
                            counts=[sum(f["counts"][i] for f in forms) for i in range(4)],
                            iid=sum(f["iid"] for f in forms))
    s=support(results.values())
    ret=dict(support=s,groups=results,decision="UNASSESSABLE")
    if s["passes"]:
        n={g:rate(p) for g,p in results.items()}
        e=roles.statistic({g:[x,x] for g,x in n.items()},seed,audit,1)
        ret.update(effect=e,decision=decision(e))
    return ret


def support(parts):
    parts=list(parts)
    a=dict(pairs=sum(r["pairs"] for r in parts),groups=len(parts),parts=sum(r["parts"] for r in parts),
           words=sum(r["words"] for r in parts),events=sum(r["counts"][-1] for r in parts),
           event_groups=sum(r["counts"][-1]>0 for r in parts))
    a["passes"]=a["pairs"]>=5000 and a["groups"]>=25 and a["events"]>=50 and a["event_groups"]>=15
    return a


def rate(row):
    return Fraction(1000*(row["counts"][-1]*AREA-row["iid"]),AREA*row["pairs"])


def decision(effect):
    return next((word for key,word in (("positive","POSITIVE"),("negative","NEGATIVE"),
                ("equivalent","EQUIVALENT")) if effect[key]),"OPEN")


def compare(ledger,label,seed,audit):
    results={name:grade(ledger,name,label,seed+i,audit) for i,name in enumerate(SCOPES)}
    full,tail=(results[n]["groups"] for n in SCOPES)
    roster=sorted(full.keys() & tail.keys())
    gates={k:support(results[k]["groups"][g] for g in roster) for k in SCOPES}
    joint=dict(groups=roster,support=gates,decision="UNASSESSABLE")
    if all(a["passes"] for a in gates.values()):
        d={g:rate(tail[g])-rate(full[g]) for g in roster}
        e=roles.statistic({g:[u,u] for g,u in d.items()},seed+2,audit,1)
        joint.update(effect=e,decision=decision(e))
    return dict(scopes=results,paired=joint)


def evaluate(raw,split,fold_of,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,fold_of,audit,budget,owned)
    views={}
    for v_i,view in enumerate(VIEWS):
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[view].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        typed={w:tuple(w) for w in canonical}
        alphabet={c:chr(0xe000+i) for i,c in enumerate(sorted({a for w in canonical.values() for a in w}))}
        ledger,meta={},{}
        for f in sorted({fold_of[g] for g in pages}):
            training=[x for g,data in pages.items() if fold_of[g]!=f for slots in data.values() for x in slots]
            fits={name:ref.hidden.WidthFit([x for x in training if name=="ALL" or x.cell[1]!=0]) for name in SCOPES}
            words=sorted(fits["ALL"].familiar)
            tails=fits["NONINITIAL"].familiar
            assert set(tails)<=set(words)
            old,fig=bridge.graph_pair(words,canonical,alphabet,audit)
            full={m:spans.new_graph(old[m],words,units,audit,budget)
                  for m,units in zip(MAPS,(typed,canonical),strict=True)}
            graphs={"ALL":full,"NONINITIAL":{m:subset(g,tails,audit) for m,g in full.items()}}
            meta[str(f)]=fig|dict(types_not_first=len(tails),edges={k:{m:len(g.edges[-1]) for m,g in gs.items()}
                                   for k,gs in graphs.items()})
            checkpoint(dict(view=view,stage="FROZEN_FOLD_LAWS",fold=f,types=len(words),tail_types=len(tails)))
            for g,book in sorted(pages.items()):
                if fold_of[g]!=f:
                    continue
                output=ledger[g]={}
                for p,rows in book.items():
                    frame=ref.parity.divide(rows,audit)
                    parts=[{} for _ in frame] if frame else []
                    for name in SCOPES:
                        tail=name=="NONINITIAL"
                        model=fits[name]
                        admitted=[admit(side,model,tail) for side in frame] if frame else []
                        for i,target in enumerate(admitted):
                            parts[i][name]=observe(target,admitted[1-i],model,graphs[name],audit,budget,tail)
                    output[p]=dict(original_slots=len(rows),parts=parts)
                checkpoint(dict(view=view,stage="GROUP_COMPLETE",group=g,fold=f,pages=len(book)))
        panels={m:compare(ledger,m,2031000+100*v_i+50*i,audit) for i,m in enumerate(MAPS)}
        if not owned:
            records=tuple((panels[m]["scopes"]["ALL"]["support"]["pairs"],panels[m]["scopes"]["ALL"]["support"]["events"])
                          for m in MAPS)
            expected=(((30633,699),(30633,1043)) if v_i==0 else ((220169,4712),(220169,6694)))
            assert records==expected
        views[view]=dict(ledger=ledger,panels=panels,fits=meta,mapping_sha=sha256(encode(sorted(canonical.items()))).hexdigest())
    statuses=[p["scopes"]["NONINITIAL"]["decision"] for view in views.values() for p in view["panels"].values()]
    ready=all(x=="POSITIVE" for x in statuses)
    outcome="NONINITIAL_TRANSPORT_CONSIDERATION" if ready else "UNASSESSABLE" if "UNASSESSABLE" in statuses else "OPEN"
    return dict(outcome=outcome,transport_consideration=ready,views=views,source_policy_counts=policy,protected_access=False)

def qualify():
    from types import SimpleNamespace
    words=["ay","cby","aby","dn","ebn","z"]
    accepted=set(words)
    slots=list(ref.half.span("owned.1",["z","ay","cby","dn"]))
    fit=SimpleNamespace(familiar=accepted)
    assert [x.cell[1] for x in admit(slots,fit,False)]==[0,1,1,2]
    chosen=admit(slots,fit,True)
    assert [x.index for x in chosen]==[1,2,3] and [x.cell[1] for x in chosen]==[1,1,2]
    units={w:tuple(w) for w in words}
    allowed=accepted-{"cby","z"}
    for audit in (False,True):
        full=spans.new_graph(ref.Graph(words,audit),words,units,audit,lambda:None)
        narrowed=spans.new_graph(ref.Graph(sorted(allowed),audit),sorted(allowed),units,audit,lambda:None)
        assert subset(full,allowed,audit).edges==narrowed.edges
        assert compare({},"TYPED",2031000,audit)["paired"]["decision"]=="UNASSESSABLE"
        regimes={}
        for name,count,n,iid in (("ALL",8,240,4),("NONINITIAL",6,200,3)):
            regimes[name]=dict(pairs=n,words=30,forms={"TYPED":dict(counts=[0,0,0,count],iid=iid*AREA)})
        data={f"owned-{i}":{"p":{"parts":[regimes]}} for i in range(30)}
        result=compare(data,"TYPED",2031000,audit)
        assert all(v["decision"]=="POSITIVE" for v in result["scopes"].values())


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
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
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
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
            for r,split,folds in spans.fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt=run_once(p,base.sha(p),split,folds,out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(all(s["support"]["passes"] for s in p["scopes"].values())
                   for v in result["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["original role/index preservation","exact restricted graph",
                                "empty support and exact planted rate","both full invented phases"]))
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
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, "--audit" in sys.argv, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
