"""Refine the matched triangle requirement using the common mass on triangle types."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
import gzip
import io
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2019 as prior

control,ref,markers=prior.control,prior.ref,prior.markers
base,page,encode=prior.base,prior.page,prior.encode
VIEWS,LABELS,Q=prior.VIEWS,prior.LABELS,prior.Q
OUT="results/E2020"
REG="data/metadata/E2020_registration.json"
PROTOCOL="experiments/E2020_TRIANGLE_SUPPORT_PROTOCOL.md"
CODE="tools/E2020.py"
SOURCE=prior.SOURCE|{"results/E2019/producer.json.gz":"0c3c3f2582616a086b50c5fcf5e33b0f50e5d8f913166a9b8ff6f88fd420068a"}
ROLES=("E008_TRAIN_DERIVED","E2019_NUMERIC_TRAIN")
HARD_SECONDS=600


def read_numeric(path,digest):
    assert path in SOURCE or path.startswith(OUT+"/owned/")
    content=(ROOT/path).read_bytes()
    assert len(content)<4*1024**2 and sha256(content).hexdigest()==digest
    with gzip.GzipFile(fileobj=io.BytesIO(content)) as stream:
        data=stream.read(4*1024**2+1)
    assert len(data)<=4*1024**2
    return json.loads(data)


def triangle_vertices(links,audit):
    if audit:
        return {a for a,v in links.items() if any(c in links[b] for b,c in combinations(v,2))}
    return {a for a,v in links.items() if any(v&links[b] for b in v)}


def part_mass(target,donors,fit,graphs,vertices,archive,audit,budget):
    sizes,_=prior.index_slots(target)
    old=sum(sizes[i].total()*sizes[j].total()-prior.dot(sizes[i],sizes[j]) for i,j in prior.ROLE_PAIRS)
    n=prior.aligned_triples(*sizes,audit)
    geometry=sha256(encode([[(r.line,r.index,r.cell[1]) for r in rows] for rows in (target,donors)])).hexdigest()
    assert (len(target),old,n,geometry)==(archive["familiar"],archive["cross_role_anchor"],
                                          archive["triples"],archive["geometry_sha"])
    out=dict(n=n,geometry_sha=geometry,anchor=old)
    if not n:
        return out
    probabilities=ref.local_profiles(donors,fit,(0,1,2),audit)
    laws=[control.bound.fitpack.integer_law(p,audit) for p in probabilities.values()]
    common={w:min(p[w] for p in laws) for w in fit.familiar}
    b=sum(common.values())
    assert b==archive["mass"]
    mass={}
    for label in LABELS:
        graph,eligible=graphs[label],vertices[label]
        comp=control.reference.event_masses(common,common,graph,audit)
        assert comp==archive["forms"][label]["common"]
        x=sum(common.get(w,0) for w in eligible)
        assert 0<=x<=b
        mass[label]=x
        budget()
    return out|dict(b=b,triangle_mass=mass)


def paired_point(cols):
    d,b,t,v=cols
    old,old_gap=prior.point((d,b,t))
    new,new_gap=prior.point((d,v or b,t))
    assert 0<=v<=b and new>=old and new_gap>=old_gap
    return (old_gap,new_gap,new_gap-old_gap), (old,new)


def order_summary(values):
    by_measure=zip(*values,strict=True)
    return [[float(sorted(x)[idx]) for idx in (50,1949)] for x in by_measure]


def paired_interval(rows,seed,audit,budget):
    values=[tuple(F(r[k]) for k in ("d","b","t","r")) for _,r in sorted(rows.items())]
    n=len(values)
    totals=[sum(c) for c in zip(*values,strict=True)]
    cols=[x/n for x in totals]
    (old,new,gain),floors=paired_point(cols)
    omitted=[paired_point([(y-v)/(n-1) for y,v in zip(totals,row,strict=True)])[0] for row in values]
    deletions=[[float(min(a)),float(max(a))] for a in zip(*omitted,strict=True)]
    tight_deletion=min(row[1] for row in omitted)
    rng=Random(seed)
    draws=[]
    for i in range(2000):
        s=[int(rng.random()*n) for _ in range(n)] if audit else rng.choices(range(n),k=n)
        weights=Counter(s)
        block=[sum(values[j][k]*w for j,w in weights.items())/n for k in range(4)]
        points,_=paired_point(block)
        draws.append(points)
        if i%100==99:
            budget()
    bounds=order_summary(draws)
    exclude=min(new,tight_deletion)>prior.MARGIN and sorted(x[1] for x in draws)[50]>0
    return dict(old=float(old),new=float(new),gain=float(gain),range=bounds,deletion=deletions,
                old_floor_per_thousand=float(1000*floors[0]),new_floor_per_thousand=float(1000*floors[1]),
                b=float(cols[1]),b_triangle=float(cols[3]),raw_per_thousand=float(1000*cols[2]),
                pair_per_thousand=float(1000*cols[0]),excluded=exclude)


def describe(projection,old,seed,audit,budget):
    groups={}
    info=old["support"]
    assert set(projection)==set(old["ledger"])
    supports=[p for pages in projection.values() for ps in pages.values() for p in ps]
    assert sum(p["n"] for p in supports)==info["n"] and sum(p["anchor"] for p in supports)==info["cross_role_anchor"][0]
    out=dict(support=info,ledger=projection,decision="UNASSESSABLE")
    if not info["passes"]:
        return out
    for j,label in enumerate(LABELS):
        old_comparison=old["results"][label]
        r={}
        changed=[0,0]
        for g,stat in old_comparison["by_group"].items():
            recorded=[p for page in old["ledger"][g].values() for p in page["parts"]]
            assert prior.group_atoms(recorded,label)==stat
            cells=[p for parts in projection[g].values() for p in parts if p["n"]]
            num=sum(p["n"] for p in cells)
            assert num==stat["n"]
            b=F(sum(p["n"]*p["b"] for p in cells),num*Q)
            v=F(sum(p["n"]*p["triangle_mass"][label] for p in cells),num*Q)
            assert b==F(stat["b"]) and v<=b
            changed[0]+=sum(p["n"] for p in cells if p["triangle_mass"][label]<p["b"])
            changed[1]+=v<b
            r[g]=dict(n=num,d=stat["d"],b=stat["b"],t=stat["t"],r=str(v))
        effect=paired_interval(r,seed+j,audit,budget)
        expected=old_comparison["effect"]
        assert effect["old"]==expected["mean"]
        assert effect["range"][0]==expected["range"] and effect["deletion"][0]==expected["deletion"]
        assert effect["old_floor_per_thousand"]==expected["required_per_thousand"]
        assert effect["pair_per_thousand"]==expected["pair_excess_per_thousand"]
        assert effect["raw_per_thousand"]==expected["triangle_per_thousand"]
        groups[label]=dict(groups=r,effect=effect,changed_opportunities=changed[0],changed_groups=changed[1])
    label="THREE_FORMS_EXCLUDED" if all(x["effect"]["excluded"] for x in groups.values()) else "OPEN"
    return out|dict(results=groups,decision=label)


def evaluate(raw,archive,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    assert archive["protected_access"] is False and archive["source_policy_counts"]==policy
    assert archive["quanta"]==Q and set(archive["views"])==set(VIEWS)
    views={}
    count_pages,count_parts=0,0
    for idx,v in enumerate(VIEWS):
        old=archive["views"][v]
        canonical,inverse={},{}
        folios=defaultdict(lambda:defaultdict(list))
        for locus,r in sorted(entries[v].items()):
            control.remember(zip(r["tokens"],r["units"],strict=True),canonical,inverse)
            folios[r["group"]][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        assert set(folios)==set(old["ledger"])
        alphabet={u:chr(0xe000+i) for i,u in enumerate(sorted({c for w in canonical.values() for c in w}))}
        projected={}
        for f in sorted({folds[g] for g in folios}):
            fit=ref.hidden.WidthFit([r for g,b in folios.items() if folds[g]!=f
                                     for rows in b.values() for r in rows])
            graphs,status=control.graph_pair(fit.familiar,canonical,alphabet,audit)
            vertices={name:triangle_vertices(prior.graph_links(graphs[name]),audit) for name in LABELS}
            checkpoint(dict(view=v,stage="TRIANGLE_VERTICES",fold=f,types=status["types"],
                            triangle_types={k:len(a) for k,a in vertices.items()}))
            for g,pages in sorted(folios.items()):
                if folds[g]!=f:
                    continue
                old_pages=old["ledger"][g]
                assert set(pages)==set(old_pages)
                projected[g]={}
                for p,rows in sorted(pages.items()):
                    parent=old_pages[p]
                    assert parent["original_slots"]==len(rows)
                    frame=ref.parity.divide(rows,audit)
                    fam=[[r for r in side if r.word in fit.familiar] for side in frame] if frame else []
                    assert len(fam)==len(parent["parts"])
                    projected[g][p]=[part_mass(t,fam[1-i],fit,graphs,vertices,parent["parts"][i],audit,budget)
                                     for i,t in enumerate(fam)]
                    count_parts+=len(fam)
                    count_pages+=1
                checkpoint(dict(view=v,stage="COMMON_MASS_JOIN",fold=f,group=g,pages=len(pages)))
                budget()
        views[v]=describe(projected,old,2019000+idx*100,audit,budget)
    if not owned:
        assert (count_pages,count_parts)==(183,252)
        assert [(views[v]["support"]["n"],views[v]["support"]["groups"]) for v in VIEWS]==[(75910,27),(1422324,38)]
    return dict(views=views,source_policy_counts=policy,geometry=[count_pages,count_parts],
                outcome="/".join(views[v]["decision"] for v in VIEWS),protected_access=False)


def qualify():
    links={"a":{"b","c"},"b":{"a","c"},"c":{"a","b","d"},
           "d":{"c","e"},"e":{"d"},"f":set()}
    for audit in (False,True):
        assert triangle_vertices(links,audit)=={"a","b","c"}
    r={x:F(1,6) for x in "abcdef"}
    assert F(1,2)*F(2,9)==F(2,9)*sum(r[x] for x in "abc")
    (old,new,gain),floors=paired_point((F(1,100),F(3,10),F(1,500),F(1,10)))
    assert (old,new,gain)==(-F(1,2),F(5,2),3) and floors==(F(3,2000),F(9,2000))
    assert paired_point((F(1,100),F(3,10),F(1,500),F(0)))[0]==(-F(1,2),-F(1,2),0)


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        if peak>=512*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap reached")
    try:
        with (ROOT/out/f"{phase}_source_journal.jsonl").open("xb") as journal, (
             ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            inputs=[]
            for i,(role,(path,digest)) in enumerate(zip(ROLES,sources.items(),strict=True)):
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
                inputs.append(markers.edits.read_archive(path,digest,True) if i==0 else read_numeric(path,digest))
                budget()
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            result=evaluate(*inputs,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    begin=time.monotonic()
    try:
        qualify()
        raw=io.BytesIO()
        for row,split,folds in prior.fixture():
            raw.write(encode(row))
        string=raw.getvalue()
        path=out+"/invented_geometry.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as stream:
            stream.write(string)
        def budget():
            assert time.monotonic()-begin<600 and page.working_set()<512*1024**2
        numeric=prior.evaluate(string,split,folds,False,budget,lambda _:None,True)
        compiled=out+"/invented_numeric.json.gz"
        with gzip.open(ROOT/compiled,"xb") as stream:
            stream.write(encode(numeric))
        sources={p:base.sha(p) for p in (path,compiled)}
        for audit in (False,True):
            receipt=run_once(sources,split,folds,out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["support"]["passes"] for x in result["views"].values())
        assert any(x["changed_groups"] for w in result["views"].values() for x in w["results"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["triangles and isolated vertices","exact mean triangular probability budget",
                "new threshold and zero-mass fallback", "complete dual-input invented replay"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    audit="--audit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and reg["source_order"]==list(SOURCE)
    assert not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{path}"],cwd=ROOT)).hexdigest()==base.sha(path)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
