"""Transport the frozen noninitial replacement excess on the existing EVA scope."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1977 as transport, E2031 as bridge_study

projection, adapter, scope, setup = transport.projection, transport.adapter, transport.scope, transport.setup
TAG, GRANT = transport.TAG, transport.GRANT
base, page, encode, markers = bridge_study.base, bridge_study.page, bridge_study.encode, bridge_study.markers
ref, bridge, spans, roles = bridge_study.ref, bridge_study.bridge, bridge_study.spans, bridge_study.roles
SOURCE, VIEWS, MAPS = bridge_study.SOURCE, bridge_study.VIEWS, bridge_study.MAPS
OUT = "results/E2032"
REG = "data/metadata/E2032_registration.json"
AUTH = "data/metadata/E2032_standing_authority_application.json"
PROTOCOL = "experiments/E2032_REUSED_REPLACEMENT_PROTOCOL.md"
NEXT = "experiments/20261116_POST_E2032_PRESELECTED_TRAIN.md"
CODE = "tools/E2032.py"
PACKET = "replacement_only_noninitial_frozen_role_marginals_v1"
TRAIN_GATE = "data/metadata/E2031_closure.json"
HARD_SECONDS = 480


def fit_train(raw,grant,split,fold_of,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,fold_of,audit,budget,owned)
    trained,receipts={},{}
    for v in VIEWS:
        canonical,inverse={},{}
        slots=[]
        groups=set()
        for locus,r in sorted(entries[v].items()):
            groups.add(r["group"])
            assert r["group"] not in grant["groups"] and split[r["group"]]["split"]=="train"
            bridge.remember(zip(r["tokens"][1:],r["units"][1:],strict=True),canonical,inverse)
            slots.extend(x for x in ref.half.span(locus,r["tokens"]) if x.cell[1]!=0)
        assert all(x.index>0 and x.cell[1] in (1,2) for x in slots)
        if not owned:
            assert (len(entries[v]),len(slots))=={"ZL_EVA":(682,5000),"IT_EVA":(1575,12676)}[v]
        fit=ref.hidden.WidthFit(slots)
        words=sorted(fit.familiar)
        assert set(words)==set(canonical)
        typed={w:tuple(w) for w in words}
        glyphs={c:chr(0xe000+i) for i,c in enumerate(sorted({a for w in canonical.values() for a in w}))}
        original,shape=bridge.graph_pair(words,canonical,glyphs,audit)
        graphs={m:spans.new_graph(original[m],words,u,audit,budget)
                for m,u in zip(MAPS,(typed,canonical),strict=True)}
        trained[v]=fit,graphs
        receipts[v]=dict(status="SEALED_TRAIN_BEFORE_PROTECTED",groups=sorted(groups),words=len(slots),
            lines=len(entries[v]),types=len(words),type_sha=sha256(encode(words)).hexdigest(),
            map_sha=sha256(encode(sorted(canonical.items()))).hexdigest(),shape=shape,
            replacement_edges={m:len(g.edges[-1]) for m,g in graphs.items()})
        checkpoint(dict(stage="TRAIN_FIT_SEALED",view=v,**receipts[v]))
    return trained,receipts,policy


def summarize(ledger,label,seed,audit):
    rows={}
    for g,pages in ledger.items():
        active=[p for page in pages.values() for p in page["parts"] if p["pairs"]]
        if active:
            rows[g]=dict(pairs=sum(p["pairs"] for p in active),words=sum(p["words"] for p in active),
                         parts=len(active),iid=sum(p["forms"][label]["iid"] for p in active),
                         counts=[sum(p["forms"][label]["counts"][j] for p in active) for j in range(4)])
    s=dict(groups=len(rows),pairs=sum(r["pairs"] for r in rows.values()),
           events=sum(r["counts"][-1] for r in rows.values()),
           event_groups=sum(r["counts"][-1]>0 for r in rows.values()),
           parts=sum(r["parts"] for r in rows.values()),words=sum(r["words"] for r in rows.values()))
    s["passes"]=s["groups"]>=12 and s["pairs"]>=2000 and s["events"]>=50 and s["event_groups"]>=10
    result=dict(support=s,groups=rows,decision="UNASSESSABLE")
    if not s["passes"]:
        return result
    rates={g:bridge_study.rate(r) for g,r in rows.items()}
    effects=roles.statistic({g:[x,x] for g,x in rates.items()},seed,audit,1)
    return result|dict(effect=effects,decision=bridge_study.decision(effects))


def evaluate(lines,fitted,audit,budget,checkpoint):
    results={}
    for i,v in enumerate(VIEWS):
        fit,graphs=fitted[v]
        pages=defaultdict(lambda:defaultdict(list))
        for locus,(g,p,words) in sorted(lines[v].items()):
            slots=list(projection.tail_slots(locus,words))
            if audit:
                # Sentinel is used only to reconstruct the original index and is discarded.
                assert list(ref.half.span(locus,["a",*words]))[1:]==slots
            pages[g][p].extend(slots)
        ledger={}
        for g,book in sorted(pages.items()):
            output=ledger[g]={}
            for p,slots in book.items():
                frame=ref.parity.divide(slots,audit)
                chosen=[[x for x in side if x.word in fit.familiar] for side in frame] if frame else []
                output[p]=dict(original_noninitial=len(slots),eligible=[len(x) for x in chosen],
                    parts=[bridge_study.observe(x,chosen[1-j],fit,graphs,audit,budget,True)
                           for j,x in enumerate(chosen)])
            checkpoint(dict(stage="REUSED_NONINITIAL_EVAL",view=v,group=g,pages=len(book),role=TAG))
        panels={m:summarize(ledger,m,2032000+100*i+50*j,audit) for j,m in enumerate(MAPS)}
        results[v]=dict(ledger=ledger,panels=panels)
    flags=[p["decision"] for view in results.values() for p in view["panels"].values()]
    outcome=("REUSED_NONINITIAL_REPLACEMENT_EXCESS" if all(k=="POSITIVE" for k in flags) else
             "REUSED_UNASSESSABLE" if "UNASSESSABLE" in flags else "REUSED_OPEN")
    return dict(outcome=outcome,views=results,role=TAG,independent_confirmation=False)


def run_once(protected,train,grant,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned,role=TAG))

    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        if peak>=768*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("resource cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress, (
                ROOT/out/f"{phase}_source_journal.jsonl").open("xb") as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()

            def mark(path,digest,role):
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)

            p,h=next(iter(train.items()))
            mark(p,h,"DERIVED_TRAIN")
            fitted,receipts,policy=fit_train(markers.edits.read_archive(p,h,True),
                grant,split,folds,audit,budget,checkpoint,owned)
            assert set(fitted)==set(VIEWS)
            checkpoint(dict(stage="BOTH_TRAIN_FITS_SEALED",role="DERIVED_TRAIN",views=list(VIEWS)))

            def read(v):
                path,digest=protected[v]
                mark(path,digest,TAG)
                return scope.transport.read_once(path,digest)

            lines,coverage=projection.projected_validation(read,grant,split,audit,budget,checkpoint,owned)
            result=evaluate(lines,fitted,audit,budget,checkpoint)
            result.update(train_fit=receipts,source_policy_counts=policy,validation_projection=coverage)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,role=TAG,remaining_passes_retired=True,
            elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise

def qualify():
    projection.qualify()
    bridge_study.qualify()
    assert summarize({},"TYPED",2032000,False)["decision"]=="UNASSESSABLE"


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        qualify()
        train=out+"/invented_train.jsonl.gz"
        with gzip.open(ROOT/train,"xb") as stream:
            for row,split,folds in spans.fixture():
                stream.write(encode(row))
        g=[f"f{400+i}" for i in range(17)]
        pages=[group+face for group in g for face in ("r","v")]
        grant=dict(groups=g,pages=pages)
        for group in g:
            split[group]=dict(split="validation",pages=[group+"r",group+"v"])
        sources={}
        for v in VIEWS:
            p=out+"/invented_"+v+".jsonl.gz"
            with gzip.open(ROOT/p,"xb") as stream:
                offset=0
                for i,folio in enumerate(pages):
                    for line in range(1,9):
                        for index in range(1,13):
                            word="ebn" if index==12 else "zzzz" if (i,line,index)==(0,2,1) else "dn"
                            entry=dict(source_index=offset,locus=f"{folio}.{line}",index=index,
                                       page=folio,group=folio[:-1],base=list(word),role="UNUSED",
                                       q=False,y="UNUSED",excluded=False,analysis_role="validation")
                            stream.write(json.dumps(entry,separators=(",",":")).encode()+b"\n")
                        offset+=1
            sources[v]=p,base.sha(p)
        outside=b'{"source_index":1,"locus":"f999r.1","index":1,"page":"f999r","group":"outside","base":INVALID}\n'
        for audit in (False,True):
            try:
                adapter.ledger(outside,grant,split,audit)
            except (AssertionError,ValueError) as error:
                assert not isinstance(error,json.JSONDecodeError)
            else:
                raise AssertionError("out-of-scope spelling was parsed")
            r=run_once(sources,{train:base.sha(train)},grant,split,folds,out,audit,"0"*40,True)
            assert r["sources_consumed"]==[train,*[sources[v][0] for v in VIEWS]]
        assert r["status"]=="AUDIT_PASS"
        replay=base.readgz(out+"/producer.json.gz")
        assert replay["outcome"]=="REUSED_NONINITIAL_REPLACEMENT_EXCESS"
        assert all(p["support"]["passes"] for r in replay["views"].values() for p in r["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=r,checks=["standing boundary and pass ceilings","scope before spelling",
                           "literal noninitial roles and exact graph","fit-before-evaluation order",
                           "planted positive and empty support","three invented inputs in both phases"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    reg,grant,auth=base.load(REG),base.load(GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert reg["role"]==auth["role"]==TAG and reg["train_sources"]==SOURCE
    assert reg["projection"]==auth["projection"]==PACKET
    assert auth["question_item_id"]==grant["question_item_id"]
    for p,k in ((REG,"registration_sha256"),(GRANT,"standing_grant_sha256"),
                (CODE,"code_sha256"),(PROTOCOL,"protocol_sha256"),(NEXT,"preselected_train_sha256"),
                (TRAIN_GATE,"positive_train_gate_sha256")):
        assert auth[k]==base.sha(p)
    assert not (set(reg["bindings"]) & (set(SOURCE)|set(grant["sources"])))
    assert all(base.sha(p)==d for p,d in reg["bindings"].items())
    gate=base.load(TRAIN_GATE)
    assert gate["status"]=="CLOSED" and gate["audit"]=="PASS" and gate["transport_consideration"] is True
    assert gate["protected_passes"]==0 and gate["sources"]==SOURCE
    assert base.load(reg["qualification"])["status"]=="PASS"
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=setup.layout_metadata()
    assert all(split[g]["split"]=="validation" and set(split[g]["pages"])>={g+"r",g+"v"} for g in grant["groups"])
    protected={v:(scope.val_path(v),grant["sources"][scope.val_path(v)]) for v in VIEWS}
    print(json.dumps(run_once(protected,SOURCE,grant,split,folds,OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
