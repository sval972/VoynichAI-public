"""Transport the intact-line interrupted return constraint to standing reused pages."""
from collections import defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2134 as custody, E2170 as floor

SOURCE, VIEWS, HARD_SECONDS = floor.SOURCE, floor.VIEWS, floor.HARD_SECONDS
base, page, encode = floor.base, floor.page, floor.encode
projection, adapter, scope, setup = custody.projection, custody.adapter, custody.scope, custody.setup
TAG, GRANT = custody.TAG, custody.GRANT
OUT = "results/E2171"
REG = "data/metadata/E2171_registration.json"
AUTH = "data/metadata/E2171_standing_authority_application.json"
PROTOCOL = "experiments/E2171_REUSED_INTERRUPTED_LINE_FLOOR_PROTOCOL.md"
NEXT = "experiments/20261118_POST_E2171_PRESELECTED_TRAIN.md"
CODE = "tools/E2171.py"
TRAIN_GATE = "data/metadata/E2170_closure.json"
PACKET = "interrupted_return_coherent_line_floor_v1"
LIMITS = {"ALL": (1000, 80, 12, 12, 8), "WITHIN_LINE": (350, 40, 10, 8, 6)}


def fit_train(raw, grant, split, folds, audit, budget, checkpoint, owned):
    entries, policy = floor.markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    original = floor.grouped.input_rows(raw, entries, audit, budget)
    models, seals, tables = {}, {}, {}
    for view in VIEWS:
        rows = original[view]
        groups = sorted({r["group"] for r in rows})
        assert groups and not set(groups).intersection(grant["groups"])
        assert all(split[g]["split"] == "train" for g in groups)
        if not owned:
            assert (len(entries[view]), len(rows)) == projection.EXPECTED["TRAIN"][view]
        q, stock, proof = floor.joint.fitted(rows, audit, budget)
        spec = sorted((r["role"], r["word"], r["units"], r["parts"]) for r in rows)
        roles = sorted({r["role"] for r in rows})
        probes = sorted(stock | {"a"*n for n in range(1, floor.joint.CAP+1)}
                        | {"q"+"a"*(n-2)+"y" for n in range(2, floor.joint.CAP+1)})
        tables[view] = proof | dict(probability_check={
            r: [list(q(w, r)) for w in probes] for r in roles})
        models[view] = q
        seals[view] = dict(words=len(rows), lines=len(entries[view]), groups=groups, roles=roles,
                           sufficient_input_sha256=sha256(encode(spec)).hexdigest(),
                           probes_sha256=sha256(encode(probes)).hexdigest(), probes=len(probes))
        checkpoint(dict(stage="TRAIN_FIT_SEALED", view=view, words=len(rows), groups=groups))
    return models, seals, policy, tables


def validation_rows(lines, coverage, audit):
    rows = {}
    for view in VIEWS:
        selected = custody.order.project(lines[view], coverage[view], audit)
        assert selected and max(len(r["word"]) for r in selected) <= floor.joint.CAP
        ids = {r["locus"]: r["source_index"] for r in coverage[view]["lines"]}
        assert len(ids) == len(lines[view]) == len(set(ids.values()))
        assert all(r["source_index"] == ids[r["locus"]] for r in selected)
        assert selected == sorted(selected, key=lambda r:(r["page"], r["source_index"], r["i"]))
        rows[view] = [r | dict(fold=None, source_line_start=r["source_index"]) for r in selected]
    return rows


def group_ledger(current, alternate, q, audit, budget, checkpoint, view):
    changed, counts, proof = floor.alternatives(current, alternate, audit, budget)
    groups = defaultdict(lambda: defaultdict(list))
    for r in current:
        groups[r["group"]][r["page"]].append(r)
    book = {}
    for g, pages in sorted(groups.items()):
        values = defaultdict(list)
        for rows in pages.values():
            z = floor.page_record(rows, changed, q, audit, budget)
            for i,panel in enumerate(floor.PANELS):
                triplet = slice(3*i, 3*i+3)
                values[panel].append(dict(slots=z["geometry"].get(panel,0),
                    changed=z["variables"][panel], width=max(z["frontier"]),
                    levels={k:z["levels"][k.lower()][triplet] for k in floor.LEVELS}))
            budget()
        book[g] = {p:dict(slots=sum(x["slots"] for x in v), changed=sum(x["changed"] for x in v),
            width=max(x["width"] for x in v), levels={
                k:[fsum(x["levels"][k][0] for x in v), *(
                    sum(x["levels"][k][j] for x in v) for j in (1,2))] for k in floor.LEVELS})
            for p,v in values.items()}
        checkpoint(dict(stage="REUSED_GROUP_COMPLETE", view=view, group=g, role=TAG))
    return book, dict(counts=counts, identity_sha256=proof)


def assess(book, panel, seed, audit):
    groups = {g: p[panel] for g,p in book.items() if p[panel]["slots"]}
    gs = tuple(groups.values())
    support = [sum(x["slots"] for x in gs), sum(x["levels"]["FLOOR"][1] for x in gs),
               sum(x["levels"]["FLOOR"][1]>0 for x in gs), sum(x["changed"] for x in gs),
               sum(x["changed"]>0 for x in gs)]
    assessable = all(a >= b for a,b in zip(support, LIMITS[panel], strict=True))
    checks = dict(zip(("slots", "minimum_returns", "minimum_return_groups", "changed_lines",
                       "changed_groups"), support, strict=True), groups=len(gs), passes=assessable)
    levels = {}
    for i,k in enumerate(floor.LEVELS):
        rates = {g: x["levels"][k][0]/x["slots"] for g,x in groups.items()}
        levels[k] = dict(return_opportunities=sum(x["levels"][k][1] for x in gs),
                         repeat_events=sum(x["levels"][k][2] for x in gs),
                         test=floor.memory.infer(rates,seed+i,audit,floor.MARGIN)
                         if assessable else dict(status="UNASSESSABLE"))
    return dict(support=checks, levels=levels)


def evaluate(lines, coverage, fits, audit, budget, checkpoint):
    rows = validation_rows(lines, coverage, audit)
    views = {}
    for i,view in enumerate(VIEWS):
        ledger, alignment = group_ledger(rows[view], rows[VIEWS[1-i]], fits[view],
                                         audit, budget, checkpoint, view)
        panels = {p:assess(ledger,p,2171000+i*1000+j*100,audit) for j,p in enumerate(floor.PANELS)}
        views[view] = dict(words=len(rows[view]), alignment=alignment, ledger=ledger, panels=panels)
    return dict(outcome="REUSED_"+floor.verdict(views), views=views, role=TAG,
                independent_confirmation=False, max_width_bound=floor.joint.CAP)


def coverage_receipt(coverage):
    return {v:dict(groups=r["groups"], lines=len(r["lines"]), words=r["words"],
                   role=r["role"], geometry_sha256=sha256(encode([
                       {k:x[k] for k in ("locus","page","group","source_index","words")}
                       for x in r["lines"]])).hexdigest()) for v,r in coverage.items()}


def run_once(protected, train, grant, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned, role=TAG))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress, (
                ROOT/out/f"{phase}_source_journal.jsonl").open("xb") as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            def mark(path, digest, role):
                assert path not in consumed
                journal.write(encode(dict(path=path, sha256=digest, role=role)))
                journal.flush()
                consumed.append(path)

            p,h = next(iter(train.items()))
            mark(p,h,"DERIVED_TRAIN")
            raw = floor.markers.edits.read_archive(p,h,True)
            fits, receipts, policy, tables = fit_train(raw,grant,split,folds,audit,budget,checkpoint,owned)
            assert set(fits)==set(VIEWS)
            table_path = f"{out}/{phase}_train_diagnostics.json.gz"
            assert len(encode(tables)) < 8*1024**2
            base.write(table_path,tables,True)
            seal = f"{out}/{phase}_train_seal.json"
            max_delta = None
            if audit:
                previous = base.load(f"{out}/producer_train_seal.json")
                candidate = f"{out}/producer_train_diagnostics.json.gz"
                assert previous["tables"] == {candidate:base.sha(candidate)}
                assert previous["freeze"]==freeze and previous["train_fit"]==receipts
                assert previous["source"]==train and previous["role"]=="DERIVED_TRAIN"
                max_delta = custody.comparison.strict_compare(
                    base.readgz(table_path),base.readgz(candidate))[0]
                assert max_delta < 1e-9
            base.write(seal,dict(freeze=freeze,source=train,train_fit=receipts,role="DERIVED_TRAIN",
                                  tables={table_path:base.sha(table_path)},maximum_table_delta=max_delta))
            checkpoint(dict(stage="BOTH_TRAIN_FITS_SEALED",role="DERIVED_TRAIN",views=list(VIEWS),
                            sha256=base.sha(seal)))

            def read(view):
                path,digest = protected[view]
                mark(path,digest,TAG)
                return scope.transport.read_once(path,digest)

            lines,coverage = projection.projected_validation(read,grant,split,audit,budget,checkpoint,owned)
            result = evaluate(lines,coverage,fits,audit,budget,checkpoint)
            result.update(train_fit=receipts,source_policy_counts=policy,
                          validation_projection=coverage_receipt(coverage))
        budget()
        assert len(encode(result)) < 8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,
            error_detail=str(error) if owned else "see last phase/group checkpoint",
            consumed=consumed,role=TAG,remaining_passes_retired=True,
            elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        if owned:
            raise
        raise RuntimeError(f"Native {phase} stopped: {type(error).__name__}") from None


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(actual_source_payload_reads=0,actual_protected_payload_reads=0))
    try:
        assert base.load(OUT+"/preparation/core_check.json")["status"]=="CORE_PASS"
        floor.qualify()
        adapter.qualify_scope()
        train = out+"/invented_train.jsonl.gz"
        with gzip.open(ROOT/train,"xb") as stream:
            for row,split,folds in floor.owned_records():
                stream.write(encode(row))
        groups = [f"f{400+i}" for i in range(17)]
        grant = dict(groups=groups,pages=[g+side for g in groups for side in ("r","v")])
        for g in groups:
            split[g] = dict(split="validation",pages=[g+"r",g+"v"])
        protected = {}
        for view in VIEWS:
            p = out+"/invented_"+view+".jsonl.gz"
            with gzip.open(ROOT/p,"xb") as stream:
                for r in custody.order.authorized.transport.transport.fake_query(view,groups):
                    idx,j = r["source_index"],r["index"]
                    a = ("q" if view=="IT_EVA" and idx%5==0 else "g")+"ad"
                    w = ("abc",a,"abcd",a,"zz","acd","aqd","acde")[j-1]
                    record = r | dict(base=list(w))
                    stream.write(json.dumps(record,separators=(",",":")).encode()+b"\n")
            protected[view] = p,base.sha(p)
        inventory = [train,*[protected[v][0] for v in VIEWS]]
        freeze = "0"*40
        for audit in (False,True):
            custody.check_input_progress(out,audit,freeze,inventory)
            receipt = run_once(protected,{train:base.sha(train)},grant,split,folds,out,audit,freeze,True)
            assert receipt["sources_consumed"]==inventory
        assert receipt["status"]=="AUDIT_PASS"
        assert receipt["outcome"]=="REUSED_RESET_SHORTFALL_SURVIVES_LINE_CHOICES"
        result = base.readgz(out+"/producer.json.gz")
        assert all(result["views"][v]["panels"][p]["support"]["passes"] for v in VIEWS for p in floor.PANELS)
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error), actual_source_payload_reads=0, actual_protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",actual_source_payload_reads=0,
        actual_protected_payload_reads=0,complete=receipt,checks=[
        "source allowlist checks before spelling",
        "aggregate bounds and corners independently qualified",
        "separate train fits sealed and audited before either reused query",
        "full owned positive support and independent numeric result agreement"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    reg,grant,auth = base.load(REG),base.load(GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert reg["role"]==auth["role"]==TAG and reg["train_sources"]==SOURCE
    assert reg["projection"]==auth["projection"]==PACKET
    assert auth["question_item_id"]==grant["question_item_id"]
    for p,k in ((REG,"registration_sha256"),(GRANT,"standing_grant_sha256"),
                (CODE,"code_sha256"),(PROTOCOL,"protocol_sha256"),(NEXT,"preselected_train_sha256"),
                (TRAIN_GATE,"positive_train_gate_sha256")):
        assert auth[k]==base.sha(p)
    assert not (set(reg["bindings"]) & (set(SOURCE) | set(grant["sources"])))
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    gate = base.load(TRAIN_GATE)
    assert gate["status"]=="CLOSED" and gate["audit"]=="PASS"
    assert gate["outcome"]=="RESET_SHORTFALL_SURVIVES_LINE_CHOICES"
    assert {gate["source"]["path"]:gate["source"]["sha256"]}==SOURCE
    assert gate["source"]["role"]=="DERIVED_E008_TRAIN_ONLY" and gate["source"]["remaining"]==0
    assert all(gate["results"]["views"][v]["panels"][p]["levels"]["FLOOR"]["status"]=="POSITIVE"
               for v in VIEWS for p in floor.PANELS)
    assert base.load(reg["qualification"])["status"]=="PASS"
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds = setup.layout_metadata()
    assert all(split[g]["split"]=="validation" and set(split[g]["pages"])>={g+"r",g+"v"}
               for g in grant["groups"])
    protected = {v:(scope.val_path(v),grant["sources"][scope.val_path(v)]) for v in VIEWS}
    audit = "--audit" in sys.argv
    custody.check_input_progress(OUT,audit,freeze,[*SOURCE,*[protected[v][0] for v in VIEWS]])
    print(json.dumps(run_once(protected,SOURCE,grant,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
