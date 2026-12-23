"""Role-only correction to the retired E2175 scientific comparison."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2124 as spacing, E2170 as floor, E2172 as variant
from tools import E2179_spacing_roles as bounds

SOURCE,VIEWS,HARD_SECONDS=floor.SOURCE,floor.VIEWS,floor.HARD_SECONDS
base,page,encode,markers=floor.base,floor.page,floor.encode,floor.markers
OUT="results/E2179"
REG="data/metadata/E2179_proposal_registration.json"
PROTOCOL="experiments/PROPOSED_E2175_ROLE_SCHEMA_EXCEPTION.md"
CODE="tools/E2179.py"
AUTH="data/metadata/E2179_role_exception_authority.json"
LEVELS=("FLOOR","CEILING","JOIN","SPLIT")
SUPPORT={"ALL":(1000,150,20),"WITHIN_LINE":(400,75,15)}


def pair_lines(recorded,budget):
    strict,separated,joined=(recorded[policy] for policy in spacing.POLICIES)
    both=set(separated)&set(joined)
    assert set(strict)<=both and all(strict[l]==separated[l]==joined[l] for l in strict)
    groups=defaultdict(lambda:defaultdict(list))
    changed=defaultdict(list)
    invalid=[]
    identical=0
    optional_count=0
    changed_first=0
    for loc in sorted(both):
        budget()
        a,b=joined[loc],separated[loc]
        if a[:4]!=b[:4] or "".join(a[-1])!="".join(b[-1]):
            invalid.append([loc,"identity_or_tape"])
            continue
        ca,cb=spacing.offsets(a[-1]),spacing.offsets(b[-1])
        if ca==cb:
            assert a==b
            identical+=1
            options=(a[-1],)
        elif not set(ca)<set(cb) or loc in strict:
            invalid.append([loc,"different_non_nested_or_strict"])
            continue
        else:
            options=(a[-1],b[-1])
            additions=len(cb)-len(ca)
            changed[a[0]].append([loc,additions,int(ca[1]!=cb[1])])
            optional_count+=additions
            changed_first+=ca[1]!=cb[1]
        g,p,fold,identity=a[:4]
        groups[g][p].append((identity[2],loc,options))
    book={g:{p:sorted(lines) for p,lines in pages.items()} for g,pages in groups.items()}
    stats=dict(matched=len(both),identical=identical,affected=sum(map(len,changed.values())),
               affected_groups=len(changed),only_split=sorted(set(separated)-both),
               only_join=sorted(set(joined)-both),inadmissible=invalid,optional=optional_count,
               changed_first=changed_first,affected_line_ids=dict(changed))
    assert sum(len(p) for q in book.values() for p in q.values())==stats["matched"]-len(invalid)
    return book,stats


def measure_page(lines,masked,audit,budget):
    def terms(a,b,c,role):
        if variant.redraw.shape(a)==variant.redraw.shape(c) and variant.redraw.shape(b)!=variant.redraw.shape(a):
            assert len(a)<=floor.joint.CAP,"Q_WIDTH_OUT_OF_TABLE"
        exact,r,hit,near,_,neighbor=variant.return_measures(a,b,c,role,masked,audit)
        return 1,r,hit,neighbor,exact,near

    graph,width,edges=bounds.compile_lines([x[2] for x in lines],terms,audit,budget)
    identity=sha256(encode([(s,l,[list(map(len,p)) for p in opts]) for s,l,opts in lines])).hexdigest()
    audit_edges=[[[e.start,e.end,e.option,list(e.features)] for e in layer] for layer in graph]
    return graph,dict(lines=len(lines),max_states=width,edge_count=edges,
                      reading_geometry_sha256=identity,layers=audit_edges)


def summarize_group(groups,panel,seed,audit):
    chosen={g:z["bounds"][panel] for g,z in groups.items() if z["bounds"][panel]["min_additive"][0]}
    minimum=sum(x["min_additive"][0] for x in chosen.values())
    maximum=sum(x["max_additive"][0] for x in chosen.values())
    returns=sum(x["min_additive"][1] for x in chosen.values())
    return_groups=sum(x["min_additive"][1]>0 for x in chosen.values())
    ok=all(x>=y for x,y in zip((minimum,returns,return_groups),SUPPORT[panel],strict=True))
    support=dict(minimum_windows=minimum,maximum_windows=maximum,minimum_returns=returns,
                 minimum_return_groups=return_groups,groups=len(chosen),passes=ok,
                 zero_minimum_window_groups=sorted(set(groups)-set(chosen)))
    events={}
    for i,(event,count,score) in enumerate((("EXACT",2,4),("DISTINCT",3,5))):
        z={}
        for j,level in enumerate(LEVELS):
            if level in ("FLOOR","CEILING"):
                rates={g:x["ratio"][event][j][j] for g,x in chosen.items()}
                window_key="min_additive" if level=="FLOOR" else "max_additive"
                totals=[sum(x[window_key][k] for x in chosen.values()) for k in (0,1,count)]
            else:
                rates={g:x["corners"][level][score]/x["corners"][level][0] for g,x in chosen.items()}
                totals=[sum(x["corners"][level][k] for x in chosen.values()) for k in (0,1,count)]
            z[level]=dict(windows=totals[0],returns=totals[1],events=totals[2],
                          test=floor.memory.infer(rates,seed+10*i+j,audit,floor.MARGIN)
                          if ok else dict(status="UNASSESSABLE"))
        events[event]=z
    return dict(support=support,events=events)


def verdict(views):
    z=views["ZL_EVA"]
    main=z["panels"]["ALL"]
    if not main["support"]["passes"] or z["pairing"]["affected"]<300 or z["pairing"]["affected_groups"]<20:
        return "UNASSESSABLE_PRIMARY"
    states={e:x["FLOOR"]["test"]["status"] for e,x in main["events"].items()}
    if states["EXACT"]==states["DISTINCT"]=="POSITIVE":
        return "EXACT_AND_DISTINCT_SURVIVE_SPACING_CHOICES"
    if states["EXACT"]=="POSITIVE":
        return "EXACT_SURVIVES_DISTINCT_UNRESOLVED"
    if states["DISTINCT"]=="POSITIVE":
        return "DISTINCT_SURVIVES_EXACT_UNRESOLVED"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    strict=floor.grouped.input_rows(raw,entries,audit,budget)
    recorded=spacing.alternatives(raw,split,folds,budget)
    views={}
    for i,view in enumerate(VIEWS):
        roles=recorded[view]
        assert set(roles["strict-v1"])==set(entries[view])
        assert all(len(roles[p])==policy[view[:2]+"|"+p] for p in spacing.POLICIES)
        geometry,pairing=pair_lines(roles,budget)
        if view=="IT_EVA":
            assert roles["strict-v1"]==roles["uncertain-split-v1"]==roles["uncertain-join-v1"]
            assert not any(pairing[x] for x in ("affected","only_split","only_join","inadmissible"))
        if not owned:
            assert (pairing["matched"],pairing["identical"])==((1211,682),(1575,1575))[i]
            if view=="ZL_EVA":
                assert (pairing["affected"],pairing["affected_groups"],pairing["optional"],
                        pairing["changed_first"],len(pairing["only_split"]))==(529,43,790,97,5)
                assert not pairing["only_join"] and not pairing["inadmissible"]
        fits,ledger={},{}
        old_groups={r["group"] for r in strict[view]}
        for f in range(5):
            reserved=(f+1)%5
            held={g for g in geometry if folds[g]==f}
            trained={g for g in old_groups if folds[g] not in (f,reserved)}
            reserve={g for g in old_groups if folds[g]==reserved}
            train=[r for r in strict[view] if r["group"] in trained]
            assert held and reserve and trained and not (held&trained or held&reserve)
            q,masked,_,proof=variant.redraw.fitted(train,audit,budget)
            probes=variant.check_fit(q,masked,train,budget)
            fits[str(f)]=dict(train=sorted(trained),reserved=sorted(reserve),held=sorted(held),
                              fit_words=len(train),proof=proof,probes=probes)
            checkpoint(dict(stage="FIT_SEALED",view=view,fold=f))
            for g in sorted(held):
                graphs,pages={},{}
                for p,lines in sorted(geometry[g].items()):
                    graphs[p],pages[p]=measure_page(lines,masked,audit,budget)
                group=bounds.group_bounds(list(graphs.values()),audit,budget)
                ledger[g]=dict(pages=pages,bounds=group)
                checkpoint(dict(stage="GROUP_COMPLETE",view=view,group=g,pages=len(pages)))
        assert set(ledger)==set(geometry)
        panels={p:summarize_group(ledger,p,2175000+1000*i+100*j,audit)
                for j,p in enumerate(bounds.PANELS)}
        if view=="IT_EVA":
            assert all(e["JOIN"]["events"]==e["SPLIT"]["events"] and
                       e["JOIN"]["windows"]==e["SPLIT"]["windows"]
                       for panel in panels.values() for e in panel["events"].values())
            if not owned:
                result=panels["ALL"]["events"]
                assert (result["EXACT"]["JOIN"]["windows"],result["EXACT"]["JOIN"]["returns"],
                        result["EXACT"]["JOIN"]["events"],result["DISTINCT"]["JOIN"]["events"])==(12121,936,129,170)
        views[view]=dict(pairing=pairing,fits=fits,ledger=ledger,panels=panels)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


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


def fixture():
    split_only=0
    for row,split,folds in variant.fixture():
        for policy in spacing.POLICIES:
            yield row | dict(view=row["source"]+"|"+policy),split,folds
        if row["source"]!="ZL" or len(row["tokens"])<4:
            continue
        page_id,index=row["locus_id"].rsplit(".",1)
        loc=page_id+"."+str(20000+int(index))
        words=row["tokens"]
        pivot=0 if int(index)%3==0 else 1
        joined=[*words[:pivot],words[pivot]+words[pivot+1],*words[pivot+2:]]
        for policy,value in (("uncertain-join-v1",joined),("uncertain-split-v1",words)):
            r=row | dict(view="ZL|"+policy,locus_id=loc,tokens=value,
                         source_line_start=row["source_line_start"]+20000,
                         source_line_end=row["source_line_end"]+20000)
            yield r,split,folds
        if split_only<5:
            split_only+=1
            yield r | dict(locus_id=page_id+"."+str(30000+int(index)),
                           source_line_start=row["source_line_start"]+30000,
                           source_line_end=row["source_line_end"]+30000),split,folds


def owned():
    folder=OUT+"/owned/"+str(time.time_ns())
    base.write(folder+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        assert base.load("results/E2175/preparation/core_check.json")["status"]=="CORE_PASS"
        assert floor.grouped.prior.whole.prior.prefix.role is bounds.layout.role
        floor.qualify()
        p=folder+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,folder,False,"0"*40,True)
        floor.verify_producer_receipt(folder,"0"*40,p)
        receipt=run_once(p,digest,split,folds,folder,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(folder+"/producer.json.gz")
        z=result["views"]["ZL_EVA"]
        assert z["pairing"]["affected"]>=300 and z["pairing"]["affected_groups"]>=20
        assert len(z["pairing"]["only_split"])==5 and z["pairing"]["changed_first"]>0
        support=z["panels"]["ALL"]["support"]
        assert support["passes"] and support["minimum_windows"]<support["maximum_windows"]
        assert receipt["outcome"]=="EXACT_AND_DISTINCT_SURVIVE_SPACING_CHOICES"
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=[
        "exact source policy identity, nested masks and unmatched-only rows",
        "variable feasible denominator and full forward and backward phase outputs",
        "complete planted exact and distinct positive group bounds and IT fixed control"]))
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
    if "--proposal-preflight" in sys.argv:
        print("PROPOSAL_CHECK_PASS",json.dumps(dict(phase_started=False)))
        return
    grant=base.load(AUTH)
    assert grant["status"]=="EXACT_ROLE_ONLY_HUMAN_GRANT"
    assert grant["human_instruction"]=="Authorize this exact role-only exception"
    assert grant["question_item_id"] and grant["human_reply_recorded"] is True
    assert grant["source"]==SOURCE and grant["passes"]==dict(producer=1,auditor=1)
    assert grant["protocol_sha256"]==base.sha(PROTOCOL) and grant["registration_sha256"]==base.sha(REG)
    proposal=grant["proposal_commit"]
    assert len(proposal)==40 and subprocess.run(
        ["git","merge-base","--is-ancestor",proposal,freeze],cwd=ROOT,check=False).returncode==0
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{proposal}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    assert sha256(subprocess.check_output(["git","show",f"{freeze}:{AUTH}"],cwd=ROOT)).hexdigest()==base.sha(AUTH)
    previous_failure=base.load("data/metadata/E2175_closure.json")
    assert previous_failure["status"]=="CLOSED_ORIGINAL_FAILURE"
    assert previous_failure["source"]["remaining"]==0 and previous_failure["no_rerun"] is True
    assert all(base.sha(path)==digest for path,digest in previous_failure["hashes"].items())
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
