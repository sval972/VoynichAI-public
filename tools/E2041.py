"""Evaluate edge-confined and interior-confined template ceilings."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2031 as previous, E2039 as annotated

spans,bridge,base,page,encode=previous.spans,previous.bridge,previous.base,previous.page,previous.encode
ref,markers,roles=previous.ref,previous.markers,previous.roles
SOURCE,VIEWS,MAPS,Q=previous.SOURCE,previous.VIEWS,previous.MAPS,previous.Q
AREA=Q*Q
OUT="results/E2041"
REG="data/metadata/E2041_registration.json"
PROTOCOL="experiments/E2041_REPLACEMENT_LOCATION_CEILINGS_PROTOCOL.md"
CODE="tools/E2041.py"
HARD_SECONDS=600
SITES=("FIRST","LAST","INTERIOR")
EVENTS=("EDGE","INTERIOR")
ANCHOR=(((30633,699,14.753694016),(30633,1043,16.914896360)),
        ((220169,4712,15.518906208),(220169,6694,22.590856764)))


def partition(graph, units, audit):
    edges=defaultdict(list)
    for a,b in graph.edges[-1]:
        first,last=(units[a],units[b]) if len(units[a])<len(units[b]) else (units[b],units[a])
        sites=annotated.indices(first,last,audit)
        assert len(sites)==1 and not annotated.prior.deletions(first,last,audit)
        i=sites[0]
        j=0 if i==0 else 1 if i==len(first)-1 else 2
        edges[SITES[j]].append((a,b))
    result=bridge.graph_from([edges[k] for k in SITES])
    assert sum(len(g) for g in result.edges)==len(graph.edges[-1])
    return result


def observe(target, donors, fit, graphs, audit, budget):
    counts={m:spans.cross_counts(target,g,audit) for m,g in graphs.items()}
    geometry={m:{r:x[0] for r,x in p.items()} for m,p in counts.items()}
    assert geometry[MAPS[0]]==geometry[MAPS[1]]
    n=sum(geometry[MAPS[0]].values())
    receipt=dict(pairs=n,words=len(target),donors=len(donors),maps={})
    if not n:
        return receipt
    native_roles=sorted({x.cell[1] for x in target})
    laws=ref.local_profiles(donors,fit,native_roles,audit)
    packed={r:bridge.bound.fitpack.integer_law(v,audit) for r,v in laws.items()}
    receipt["marginal_sha"]=sha256(encode([(r,sorted(x.items())) for r,x in sorted(packed.items())])).hexdigest()
    for m,graph in graphs.items():
        table=[]
        for (a,b),(opportunities,_,*located) in counts[m].items():
            expected=bridge.reference.event_masses(packed[a],packed[b],graph,audit)[1:]
            assert len(located)==len(expected)==len(SITES)
            table.append(dict(roles=[a,b],pairs=opportunities,sites=located,products=expected))
        receipt["maps"][m]=table
        budget()
    return receipt


def rate(n, count, expectation):
    return F(1000*(count*AREA-expectation),n*AREA)


def gather(ledger, m):
    groups={}
    for g,book in ledger.items():
        n=w=ps=0
        counts=[0]*len(SITES)
        expectation=[0]*len(SITES)
        for frames in book.values():
            for p in frames:
                if not p["pairs"]:
                    continue
                n+=p["pairs"]
                w+=p["words"]
                ps+=1
                for row in p["maps"][m]:
                    for j,count in enumerate(row["sites"]):
                        counts[j]+=count
                        expectation[j]+=row["pairs"]*row["products"][j]
        if n:
            groups[g]=dict(pairs=n,words=w,parts=ps,observed=counts,expected=expectation)
    return groups


def verdict(panels):
    excluded=[mode for k,mode in (("INTERIOR","EDGE_ONLY"),("EDGE","INTERIOR_ONLY"))
              if all(p["tests"][k]["status"]=="POSITIVE" for p in panels)]
    if len(excluded)==2:
        return "BOTH_EXCLUSIVE_CLASSES_EXCLUDED"
    if excluded:
        return excluded[0]+"_EXCLUDED"
    if any(x["status"]=="UNASSESSABLE" for p in panels for x in p["tests"].values()):
        return "UNASSESSABLE"
    return "OPEN"


def assess(ledger, m, seed, audit):
    groups=gather(ledger,m)
    n=sum(p["pairs"] for p in groups.values())
    k=len(groups)
    observed=[sum(x["observed"][i] for x in groups.values()) for i in range(len(SITES))]
    total_mean=(float(sum(rate(x["pairs"],sum(x["observed"]),sum(x["expected"]))
                         for x in groups.values())/k) if k else None)
    tests={}
    for i,(endpoint,cols) in enumerate(zip(EVENTS,((0,1),(2,)),strict=True)):
        datas={g:(x["pairs"],sum(x["observed"][j] for j in cols),sum(x["expected"][j] for j in cols))
               for g,x in groups.items()}
        support=dict(pairs=n,groups=k,events=sum(x[1] for x in datas.values()),
            event_groups=sum(x[1]>0 for x in datas.values()))
        support["passes"]=n>=5000 and k>=25 and support["events"]>=50 and support["event_groups"]>=15
        r=tests[endpoint]=dict(support=support,status="UNASSESSABLE")
        if k:
            r.update(observed=float(sum(F(1000*b,a) for a,b,c in datas.values())/k),
                     ceiling=float(sum(F(1000*c,AREA*a) for a,b,c in datas.values())/k))
        if support["passes"]:
            d={g:[rate(*x)]*2 for g,x in datas.items()}
            effect=roles.statistic(d,seed+i,audit,1)
            r.update(status=previous.decision(effect),effect=effect)
    return dict(pairs=n,original_G=sum(observed),full_G_excess=total_mean,site_counts=dict(zip(SITES,observed,strict=True)),
                groups=groups,tests=tests)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        typed={w:tuple(w) for w in canonical}
        alpha={x:chr(0xe000+i) for i,x in enumerate(sorted({u for w in canonical.values() for u in w}))}
        ledger,frames={},{}
        for f in sorted({folds[g] for g in pages}):
            fit=ref.hidden.WidthFit([r for g,b in pages.items() if folds[g]!=f for rs in b.values() for r in rs])
            words=sorted(fit.familiar)
            raw_graph,meta=bridge.graph_pair(words,canonical,alpha,audit)
            site_graph={}
            for m,map_ in zip(MAPS,(typed,canonical),strict=True):
                graph=spans.new_graph(raw_graph[m],words,map_,audit,budget)
                site_graph[m]=partition(graph,map_,audit)
            frames[str(f)]=meta|dict(site_edges={m:list(map(len,graph.edges)) for m,graph in site_graph.items()})
            checkpoint(dict(view=v,stage="SITE_GRAPHS",fold=f,types=len(words)))
            for g,p in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                dest=ledger[g]={}
                for pid,row in p.items():
                    halves=ref.parity.divide(row,audit)
                    fam=[previous.admit(side,fit,False) for side in halves]
                    dest[pid]=[observe(side,fam[1-i],fit,site_graph,audit,budget) for i,side in enumerate(fam)]
                    budget()
                checkpoint(dict(view=v,stage="GROUP_COMPLETE",group=g,fold=f,pages=len(p)))
        panels={}
        for mi,m in enumerate(MAPS):
            panel=assess(ledger,m,2041000+100*vi+10*mi,audit)
            if not owned:
                n,g,rate0=ANCHOR[vi][mi]
                assert (panel["pairs"],panel["original_G"])==(n,g)
                assert abs(panel["full_G_excess"]-rate0)<1e-8
            panels[m]=panel
        views[v]=dict(ledger=ledger,folds=frames,panels=panels)
    joint=verdict([p for v in views.values() for p in v["panels"].values()])
    return dict(outcome=joint,views=views,source_policy_counts=policy,protected_access=False)


def template_keys(word, location):
    n=len(word)
    sites=[]
    for cut in (1,2):
        if cut>=n:
            continue
        offsets=(0,) if location=="FIRST" else (n-cut,) if location=="LAST" else range(1,n-cut)
        sites.extend(("CUT",word[:i],word[i+cut:]) for i in offsets)
    return Counter(sites or [("WHOLE",word,"")])


def demonstrate_location():
    # Exact positive locations under a fixed normalized shared-template law.
    words=("ay","cby","pa","pcb","rax","rbcx")
    q={w:F(1,len(words)) for w in words}
    for site_index,mode in enumerate(SITES):
        key_prob={w:{k:F(n,keys.total()) for k,n in keys.items()}
                  for w in words for keys in (template_keys(w,mode),)}
        d=defaultdict(F)
        for w,b in key_prob.items():
            for k,p in b.items():
                d[k]+=q[w]*p
        assert sum(d.values())==1
        draws={}
        for k,m in d.items():
            conditional={w:q[w]*key_prob[w].get(k,0)/m for w in words}
            assert sum(conditional.values())==1
            draws[k]={w:(q[w]+conditional[w])/2 for w in words}
        assert all(sum(p.values())==1 for p in draws.values())
        assert {w:sum(d[k]*p[w] for k,p in draws.items()) for w in words}==q
        for i,(a,b) in enumerate(zip(words[::2],words[1::2],strict=True)):
            same=key_prob[a].keys() & key_prob[b].keys()
            assert bool(same)==(site_index==i)
            total=sum(d[k]*p[a]*p[b] for k,p in draws.items())
            assert (total>q[a]*q[b])==(i==site_index)
            assert (total<q[a]*q[b])==(i!=site_index)


def qualify():
    demonstrate_location()
    words=("ay","cby","pa","pcb","rax","rbcx")
    mapping={w:tuple(w) for w in words}
    edge_groups=[(("ay","cby"),),(("pa","pcb"),),(("rax","rbcx"),)]
    edges=[pair for g in edge_groups for pair in g]
    full=bridge.graph_from(((),(),edges))
    for audit in (False,True):
        actual=partition(full,mapping,audit)
        assert list(actual.edges)==edge_groups
        q={w:Q//8 for w in words}
        q.update({"zz":Q//8,"ww":Q//8})
        expected=bridge.reference.event_masses(q,q,actual,audit)
        assert expected[1:]==[2*(Q//8)**2]*3
        assert assess({},"TYPED",2041000,audit)["tests"]["INTERIOR"]["status"]=="UNASSESSABLE"
    positive=dict(status="POSITIVE")
    open_=dict(status="OPEN")
    assert verdict([dict(tests={"EDGE":positive,"INTERIOR":positive})])=="BOTH_EXCLUSIVE_CLASSES_EXCLUDED"
    assert verdict([dict(tests={"EDGE":positive,"INTERIOR":open_})])=="INTERIOR_ONLY_EXCLUDED"
    assert verdict([dict(tests={"EDGE":open_,"INTERIOR":positive})])=="EDGE_ONLY_EXCLUDED"


def fixture():
    from tools import E2013 as source

    for row,split,folds in source.fixture():
        n=int(row["locus_id"].rsplit(".",1)[1])
        word,units,offsets=(row[k].copy() for k in ("tokens","units","spans"))
        choices={0:"ay",1:"rax",4:"cby",6:"rbcx"}
        if n%4==0:
            choices={0:"pa",1:"rbcx",4:"pcb",6:"rax"}
        for i,w in choices.items():
            word[i]=w
            units[i]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in w]
            offsets[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
        yield row|dict(tokens=word,units=units,spans=offsets),split,folds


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
            raw = markers.edits.read_archive(path, digest, True)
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
            for r,split,folds in fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(t["support"]["passes"] for v in result["views"].values()
                   for x in v["panels"].values() for t in x["tests"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact marginal-preserving template laws with opposed accessible locations","unique site partitions, product moments and forbidden-class decisions",
                                "real producer receipt and decision branches","both full invented record and scoring paths"]))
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
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
