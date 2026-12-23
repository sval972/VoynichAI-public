"""Can a fixed symbol recoding explain the unique FSG-only local contradiction?"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse,gzip,json,re,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics import native_spelling_codes as code, canonical_families as family
from tools import run_indel_partners as resource
from tools.profile_cell_runner import install_guard,resolved

SPEC="data/metadata/E2262_registration.json";OWN="results/preparation/20261123_fsg_local_code"
SOURCES=["results/E2261/producer_output.json.gz","results/E2261/producer_projection.json.gz",
         "results/E2235/producer.json.gz","data/metadata/folio_split.json"]
HASHES=["e4ce7a0155cefc9c17128d39926d4a301f9eddc2f761993c127d7442a2b1d87e","def2c8827ba5125664f596269873c8b1740480f08cb42a79744202b5eca86875",
        "a2e182c21509f4b2a54a88e6207d5b0f164f90833b4d0b5d3e90a81d9e5074d0","8bbc9d6aa1cb718e4f18b1af2ad3a07368d9aa0542d95e99d318ace087c5006e"]


def encode(o):
    return json.dumps(o,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def write(p,o):
    with p.open("xb") as f:f.write(encode(o))


def site(result,ledger,profile,split,audit,owned):
    assert profile["source_role"]=="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE" and not profile["protected_access"]
    assert result["source_sha256"]=="a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06"
    x=result["result"];overlap=[tuple(k) for k in x["overlap"]]
    assert len(set(overlap))==len(overlap) and (owned or len(overlap)==647)
    selected=[k for k,c in zip(overlap,x["matched"]["FG_FSG"]["breadth"]["local_costs"],strict=True) if c[0]]
    assert len(selected)==1
    target=selected[0];page,locus=target
    fg={tuple(r["key"]):r for r in ledger if r["disposition"]=="ACCEPT"}
    eva={v:{(r["page"],r["locus"]):r for r in profile["views"][v]["frames"]} for v in ("ZL_EVA","IT_EVA")}
    for k in overlap:
        g=fg[k]["group"];assert split[g]["split"]=="train" and k[0] in split[g]["pages"]
        assert all(v[k]["group"]==g for v in eva.values())
    assert all(x["matched"][v]["breadth"]["local_costs"][overlap.index(target)][0]==0 for v in eva)
    idx=lambda k:int(k[1].rsplit(".",1)[1])
    same=[k for k in overlap if k[0]==page and k!=target]
    prior=max((k for k in same if idx(k)<idx(target)),key=idx,default=None)
    after=min((k for k in same if idx(k)>idx(target)),key=idx,default=None)
    controls=[k for k in (prior,after) if k is not None]
    rows={k[1]:{"FG_FSG":fg[k]["words"],**{v:positions[k]["text"].split(" ") for v,positions in eva.items()}} for k in [target,*controls]}
    groups={v:family.counts([dict(group="g",text=" ".join(ws))],audit)["g"] for v,ws in rows[locus].items()}
    stored={tuple(k):es for k,g,es in x["fg_edges"]}
    assert groups["FG_FSG"]==stored[target]
    edges=[(a,b) for a,b,n in groups["FG_FSG"]]
    paths=family.path_triples(edges)
    assert paths and all(not family.path_triples([(a,b) for a,b,n in groups[v]]) for v in eva)
    pathwords=sorted({t for path in paths for i in path for t in edges[i]})
    return dict(page=page,locus=locus,group=fg[target]["group"],controls=[k[1] for k in controls],
                rows=rows,fg_paths=[[list(edges[i]) for i in path] for path in paths],edges=groups,pathwords=pathwords)


def work(p,audit,checkpoint):
    focus=p["locus"];source=p["rows"][focus]["FG_FSG"];views={}
    for v in ("ZL_EVA","IT_EVA"):
        target=p["rows"][focus][v];controls=[(p["rows"][k]["FG_FSG"],p["rows"][k][v]) for k in p["controls"]]
        findings=code.compare_world((source,target),controls,audit)
        ranks=[i for i,w in enumerate(source) if w in p["pathwords"]]
        if len(source)==len(target):
            items=[([source[i]],[target[i]]) for i in ranks]
            for bound in (1,None):
                findings["PATH_RANKS/FG_TO_EVA/WORDS/"+("ONE" if bound else "VARIABLE")]=code.solve(items,True,bound,audit)
            locus_links=Counter()
            paths={tuple(edge) for path in p["fg_paths"] for edge in path}
            for i in ranks:
                for j in ranks:
                    if (source[i],source[j]) not in paths:continue
                    a,b=sorted((target[i],target[j]),key=len)
                    label="exact" if a==b else "indel" if len(b)==len(a)+1 and any(b[:k]+b[k+1:]==a for k in range(len(b))) else "other"
                    locus_links[label]+=1
            positional=dict(status="EQUAL_WORD_COUNT_RANK_ASSUMPTION",positions=ranks,edge_dispositions=dict(locus_links))
        else:positional=dict(status="UNEQUAL_WORD_COUNTS_NO_RANK_MATCH",positions=ranks)
        views[v]=dict(tests=findings,rank=positional)
        checkpoint(v,[(k,t["status"],t["nodes"]) for k,t in findings.items()])
    return views


def decision(views):
    final={}
    for v,info in views.items():
        r=info["tests"]
        values=[r["TARGET/FG_TO_EVA/"+k]["status"] for k in ("WORDS/ONE","WORDS/VARIABLE","JOINED/VARIABLE")]
        if values[0]=="YES":reason="ONE_CODE_WITH_BOUNDARIES_SUFFICES"
        elif values[:2]==["NO","YES"]:reason="VARIABLE_CODE_WITH_BOUNDARIES_SUFFICES"
        elif values[1:]==["NO","YES"]:reason="WORD_BOUNDARY_RELAXATION_RESCUES"
        elif values[2]=="NO":reason="UNGAPPED_VARIABLE_CODE_EXCLUDED"
        else:reason="CENSORED_OR_OPEN"
        final[v]=reason
    return final


def run(phase,sp,freeze):
    start=time.monotonic();audit=phase=="auditor";owned=sp!=SPEC
    if owned:assert sp in [f"{OWN}/{x}/spec.json" for x in ("recoded","inconsistent")] and freeze=="invented"
    else:assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    raw=resolved(sp).read_bytes();s=json.loads(raw)
    if owned:assert all(p.startswith(sp.rsplit("/",1)[0]+"/") for p in [*s["sources"],s["out"]])
    else:
        assert raw==subprocess.check_output(["git","show",freeze+":"+sp])
        assert (s["sources"],s["hashes"],s["out"])==(SOURCES,HASHES,"results/E2262")
    out=resolved(s["out"]);out.mkdir(parents=True,exist_ok=True)
    admitted=set();checking=set();install_guard(sp,out,admitted,checking)
    for p,h in s["bindings"].items():
        f=resolved(p);checking.add(f)
        try:assert sha256(f.read_bytes()).hexdigest()==h
        finally:checking.remove(f)
    assert not list(out.glob("*failure.json"))
    prior=json.loads((out/"producer_receipt.json").read_bytes()) if audit else None
    if prior:assert prior["freeze"]==freeze and prior["status"]=="PASS"
    write(out/(phase+"_started.json"),dict(freeze=freeze,phase=phase));seen=set();peak=0
    try:
        with (out/(phase+"_admissions.jsonl")).open("xb") as journal,(out/(phase+"_progress.jsonl")).open("xb") as log:
            def checkpoint(*row):
                nonlocal peak
                peak=max(peak,resource.parent.local.previous.working_set())
                assert time.monotonic()-start<600 and peak<768*1024**2
                log.write(encode(row)+b"\n");log.flush()
            args=[]
            for i,(p,h) in enumerate(zip(s["sources"],s["hashes"],strict=True)):
                assert p not in seen;seen.add(p)
                journal.write(encode([p,h])+b"\n");journal.flush()
                q=resolved(p);admitted.add(q)
                try:body=q.read_bytes()
                finally:admitted.remove(q)
                if i==1:body=gzip.decompress(body)
                assert sha256(body).hexdigest()==h
                if i in (0,2):body=gzip.decompress(body)
                args.append(json.loads(body))
            panel=site(*args,audit,owned);del args
            checkpoint("panel",panel["page"],panel["locus"],panel["controls"])
            data=work(panel,audit,checkpoint)
            payload=gzip.compress(encode(dict(panel=panel,views=data)),mtime=0)
            with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            rawdecision=decision(data);final=rawdecision
            if prior:
                orig=(out/"producer_output.json.gz").read_bytes();assert sha256(orig).hexdigest()==prior["sha256"]
                old=json.loads(gzip.decompress(orig));assert old["panel"]==json.loads(encode(panel))
                both={}
                for v,r in data.items():
                    assert old["views"][v]["rank"]==r["rank"]
                    a=old["views"][v]["tests"];b=r["tests"];assert a.keys()==b.keys()
                    statuses={}
                    for k in a:
                        pair={a[k]["status"],b[k]["status"]};assert pair!={"YES","NO"}
                        statuses[k]={"status":"YES" if "YES" in pair else "NO" if pair=={"NO"} else "NO_CONTROL" if pair=={"NO_CONTROL"} else "CENSORED"}
                    both[v]=dict(tests=statuses)
                final=decision(both)
                write(out/"combined_decisions.json",both)
            if owned:assert all(v==s["expected"] for v in final.values())
            checkpoint("complete")
            rc=dict(status="PASS",freeze=freeze,sha256=sha256(payload).hexdigest(),decision=final,
                    target_page=panel["page"],target_locus=panel["locus"],n_controls=len(panel["controls"]),
                    elapsed_seconds=time.monotonic()-start,peak_bytes=peak,admissions=len(seen))
            write(out/(phase+"_receipt.json"),rc);print(rc,flush=True)
    except BaseException as exc:
        write(out/(phase+"_original_failure.json"),dict(error=repr(exc),exposures=sorted(seen)))
        raise


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("phase",choices=("producer","auditor"));ap.add_argument("--spec",required=True);ap.add_argument("--freeze",required=True)
    a=ap.parse_args();run(a.phase,a.spec,a.freeze)
