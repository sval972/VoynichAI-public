"""Transport frozen E2194 span components under the standing exposed-EVA grant."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
from math import fsum
import gzip,json,subprocess,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2186 as custody
from tools import E2194 as previous
from tools import E2197_mixture as mixture
base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
projection,adapter,scope,setup,order=custody.projection,custody.adapter,custody.scope,custody.setup,custody.order
SOURCE,VIEWS=previous.SOURCE,previous.VIEWS
TAG,GRANT=custody.TAG,custody.GRANT
OUT="results/E2197"
REG="data/metadata/E2197_registration.json"
AUTH="data/metadata/E2197_standing_authority_application.json"
PROTOCOL="experiments/E2197_FROZEN_SPAN_REUSED_TRANSPORT_PROTOCOL.md"
NEXT="experiments/20261118_POST_SPAN_TRANSPORT_PRESELECTED_QUESTION.md"
CODE="tools/E2197.py"
TRAIN_GATE="data/metadata/E2194_closure.json"
PACKET="frozen_span_group_mixture_reused_v1"
HARD_SECONDS=750
PANELS=previous.PANELS
CONTRASTS=(("SPAN_FRESH",1,0),("SPAN_BOUNDED",1,2),("BOUNDED_FRESH",2,0))

def fit_train(raw,grant,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=previous.joint.grouped.input_rows(raw,entries,audit,budget)
    gate=base.load(TRAIN_GATE)
    assert gate["status"]=="CLOSED" and gate["audit"]=="PASS"
    assert gate["outcome"]=="SPAN_BOUNDED_EQUIVALENT"
    fits,receipts,tables={},{},{}
    for view in VIEWS:
        records=previous.line_records(material[view])
        groups={r["group"] for r in records}
        assert not groups.intersection(grant["groups"])
        assert all(split[g]["split"]=="train" for g in groups)
        stock={w for record in records for w in record["text"].split(" ")}
        laws,parameters,parts=[],[],[]
        for fold in range(5):
            reserve=(fold+1)%5
            build=[r for r in records if r["fold"] not in (fold,reserve)]
            assert build
            law=previous.span.SignLaw([r["text"] for r in build],previous.ALPHABET,audit)
            params=gate["results"]["views"][view]["parameters"][str(fold)]
            assert set(params)=={"SPAN","BOUNDED"}
            assert all(0<p["onset"]<1 and 0<p["persistence"]<1 and p["steps"]==12 for p in params.values())
            laws.append(law)
            parameters.append(params)
            parts.append(dict(fold=fold,reserve=reserve,train_groups=sorted({r["group"] for r in build}),
                symbols=law.count,spelling=law.p.tolist(),parameters=params))
            budget()
        fits[view]=laws,parameters,stock
        tables[view]=dict(alphabet=list(previous.ALPHABET),components=parts,stock=sorted(stock))
        receipts[view]=dict(status="SEALED_TRAIN_BEFORE_PROTECTED",groups=sorted(groups),records=len(records),
            words=sum(len(r["text"].split(" ")) for r in records),
            sufficient_input_sha256=sha256(encode([[r["locus"],r["page"],r["group"],r["fold"],r["text"]] for r in records])).hexdigest(),
            stock_sha256=sha256(encode(sorted(stock))).hexdigest(),stock_size=len(stock),
            parameter_witness_sha256=base.sha(TRAIN_GATE))
        checkpoint(dict(stage="TRAIN_COMPONENTS_SEALED",view=view,words=receipts[view]["words"]))
    return fits,receipts,policy,tables

def query_records(lines,coverage,audit):
    sequence={r["locus"]:r["source_index"] for r in coverage["lines"]}
    records=[]
    for locus,(group,page_id,words) in sorted(lines.items(),key=lambda x:(x[1][1],sequence[x[0]])):
        assert words and all(w and set(w)<=set(previous.ALPHABET) for w in words)
        text=" ".join(words)
        assert text[0]!=" " and text[-1]!=" " and "  " not in text
        records.append(dict(locus=locus,page=page_id,group=group,source_index=sequence[locus],text=text))
    return records

def assess(book,panel,seed,audit):
    cells={g:r for g,r in book.items() if r["panels"][panel]["n"]}
    n=sum(r["panels"][panel]["n"] for r in cells.values())
    records=sum(r["counts"]["lines"] for r in cells.values())
    ready=records>=200 and len(cells)>=12 if panel=="FULL" else n>=(150 if panel=="UNFAMILIAR" else 100) and len(cells)>=12
    tests={}
    for ci,(name,a,b) in enumerate(CONTRASTS):
        values={g:(r["panels"][panel]["sums"][a]-r["panels"][panel]["sums"][b])/r["panels"][panel]["n"] for g,r in cells.items()}
        tests[name]=previous.joint.memory.infer(values,seed+ci,audit,.005 if panel=="FULL" else .02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(n=n,lines=records,groups=len(cells),passes=ready),tests=tests)

def generation_summary(book):
    actual=np.mean([previous.moment_rates(r["observed"]) for _,r in sorted(book.items())],axis=0)
    models={}
    for model in previous.MODELS:
        predictions=np.array([np.mean([previous.moment_rates(r["generation"]["models"][model][draw]["moments"])
            for _,r in sorted(book.items())],axis=0) for draw in range(19)])
        tests={}
        for j,(name,margin) in enumerate(zip(previous.METRICS,previous.TOLERANCES,strict=True)):
            lo,hi,mean=float(predictions[:,j].min()),float(predictions[:,j].max()),float(predictions[:,j].mean())
            tests[name]=dict(actual=float(actual[j]),mean=mean,range=[lo,hi],margin=margin,
                passes=bool(lo<=actual[j]<=hi and abs(mean-actual[j])<=margin))
        models[model]=dict(joint=all(t["passes"] for t in tests.values()),tests=tests,
            zero_word_groups=[sum(r["generation"]["models"][model][k]["moments"][1]==0 for r in book.values()) for k in range(19)],
            zero_pair_groups=[sum(r["generation"]["models"][model][k]["moments"][3]==0 for r in book.values()) for k in range(19)])
    return models

def verdict(views):
    if any(not v["panels"][p]["support"]["passes"] for v in views.values() for p in ("FULL","UNFAMILIAR")):
        return "REUSED_UNASSESSABLE_SPAN_TRANSPORT"
    if all(v["panels"][p]["tests"]["SPAN_FRESH"]["status"]=="POSITIVE" for v in views.values() for p in ("FULL","UNFAMILIAR")):
        equivalent=all(v["panels"]["FULL"]["tests"]["SPAN_BOUNDED"]["status"]=="EQUIVALENT" for v in views.values())
        prefix="REUSED_SPAN_GAIN_BOUNDARY_EQUIVALENT" if equivalent else "REUSED_SPAN_GAIN_BOUNDARY_OPEN_OR_CHANGED"
        return prefix+("_JOINT_ADEQUATE" if all(v["generation"]["SPAN"]["joint"] for v in views.values()) else "_PREDICTIVE_ONLY")
    if all(v["panels"]["FULL"]["tests"]["SPAN_FRESH"]["status"]=="NEGATIVE" for v in views.values()):
        return "REUSED_FRESH_PREFERRED_FULL"
    return "REUSED_OPEN_OR_MIXED"

def evaluate(lines,coverage,fits,audit,budget,checkpoint):
    views={}
    for vi,view in enumerate(VIEWS):
        records=query_records(lines[view],coverage[view],audit)
        groups=defaultdict(list)
        for r in records:
            groups[r["group"]].append(r)
        laws,params,stock=fits[view]
        book={}
        for gi,(g,body) in enumerate(sorted(groups.items())):
            book[g]=mixture.group_record(body,laws,params,stock,219700000+vi*1000000+gi*10000,audit,budget)
            checkpoint(dict(stage="REUSED_GROUP_COMPLETE",view=view,group=g,role=TAG,
                words=book[g]["counts"]["words"],symbols=book[g]["counts"]["symbols"]))
        panels={p:assess(book,p,2197000+1000*vi+100*pi,audit) for pi,p in enumerate(PANELS)}
        views[view]=dict(words=sum(r["counts"]["words"] for r in book.values()),
            records=len(records),ledger=book,panels=panels,generation=generation_summary(book))
    return dict(outcome=verdict(views),views=views,role=TAG,independent_confirmation=False)


def run_once(protected, train, grant, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned, role=TAG))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress, (
                ROOT / out / f"{phase}_source_journal.jsonl").open("xb") as journal:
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

            p, h = next(iter(train.items()))
            mark(p, h, "DERIVED_TRAIN")
            fits, receipts, policy, tables = fit_train(markers.edits.read_archive(p, h, True),
                                              grant, split, folds, audit, budget, checkpoint, owned)
            assert set(fits) == set(VIEWS)
            table_path = f"{out}/{phase}_train_tables.json.gz"
            assert len(encode(tables)) < 8 * 1024**2
            base.write(table_path, tables, True)
            seal = f"{out}/{phase}_train_seal.json"
            maximum_table_delta = None
            if audit:
                previous = base.load(f"{out}/producer_train_seal.json")
                candidate = f"{out}/producer_train_tables.json.gz"
                assert previous["tables"] == {candidate: base.sha(candidate)}
                assert previous["freeze"] == freeze and previous["train_fit"] == receipts and previous["source"] == train
                maximum_table_delta = custody.comparison.strict_compare(tables, base.readgz(candidate))[0]
                assert maximum_table_delta < 1e-12
            base.write(seal, dict(freeze=freeze, source=train, train_fit=receipts, role="DERIVED_TRAIN",
                                  tables={table_path: base.sha(table_path)}, maximum_table_delta=maximum_table_delta))
            checkpoint(dict(stage="BOTH_TRAIN_FITS_SEALED", role="DERIVED_TRAIN", views=list(VIEWS),
                            sha256=base.sha(seal)))

            def read(v):
                path, digest = protected[v]
                mark(path, digest, TAG)
                return scope.transport.read_once(path, digest)

            lines, coverage = projection.projected_validation(read, grant, split, audit, budget, checkpoint, owned)
            result = evaluate(lines, coverage, fits, audit, budget, checkpoint)
            result.update(train_fit=receipts, source_policy_counts=policy, validation_projection=coverage)
        budget()
        assert len(encode(result)) < 16 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            role=TAG, remaining_passes_retired=True, elapsed=time.monotonic() - start,
            peak_working_set_bytes=peak))
        raise


def check_input_progress(out, audit, freeze, sources):
    phase = "auditor" if audit else "producer"
    assert not (ROOT / out / f"{phase}_started.json").exists()
    if audit:
        receipt = base.load(f"{out}/producer_complete.json")
        assert receipt["status"] == "COMPLETE" and receipt["freeze_commit"] == freeze
        assert receipt["sources_consumed"] == sources
        filename=f"{out}/producer.json.gz"
        assert receipt["outputs"] == {filename:base.sha(filename)}
        assert not (ROOT / out / "producer_original_failure.json").exists()


def qualify():
    from itertools import product
    from math import log2
    from random import Random
    projection.qualify()
    alphabet=tuple(" ab")
    laws=[previous.span.SignLaw([("aaaaa" if j<2 else "bbbbb")]*4+["ab ba"],alphabet) for j in range(5)]
    parameters=[{m:dict(onset=.2+.05*j,persistence=.4+.05*j) for m in previous.MODELS[1:]} for j in range(5)]
    totals=np.zeros(3)
    cases=0
    for a,b in product(alphabet,repeat=2):
        scores=np.empty((3,5))
        for j,(law,params) in enumerate(zip(laws,parameters,strict=True)):
            qa,qb=law.path(a),law.path(b)
            scores[0,j]=fsum(np.log2(qa))+fsum(np.log2(qb))
            for mi,m in enumerate(previous.MODELS[1:],1):
                fit=params[m]
                first,_=previous.span.filter_line(a,qa,[],alphabet,fit["onset"],fit["persistence"],m=="BOUNDED")
                second,_=previous.span.filter_line(b,qb,previous.span.make_pool([a]),alphabet,fit["onset"],fit["persistence"],m=="BOUNDED")
                scores[mi,j]=fsum(first)+fsum(second)
        for mi in range(3):
            value=mixture.log_sum(scores[mi])-log2(5)
            other=mixture.log_sum(scores[mi],True)-log2(5)
            assert abs(value-other)<1e-12
            totals[mi]+=2**value
        cases+=1
    assert np.max(np.abs(totals-1))<1e-12
    first=[fsum(np.log2(law.path("a"))) for law in laws]
    second=[fsum(np.log2(law.path("a"))) for law in laws]
    shared=mixture.log_sum(np.array(first)+second)-log2(5)
    redrawn=mixture.log_sum(first)+mixture.log_sum(second)-2*log2(5)
    assert abs(shared-redrawn)>.05
    for j in range(120):
        law=laws[j%5]
        pool=previous.span.make_pool(["ab a bba","aa bb a"])
        for bounded in (False,True):
            a,b=Random(j),Random(j)
            expected=previous.span.draw_line(1+j%31,pool,law,.35,.7,bounded,a)
            actual=mixture.draw_independent(1+j%31,pool,law,.35,.7,bounded,b)
            assert expected==actual and a.getstate()==b.getstate()
    records=[dict(page="p",locus="p.1",source_index=1,text="aaa bb"),
        dict(page="p",locus="p.2",source_index=2,text="aba bb"),
        dict(page="q",locus="q.1",source_index=3,text="bbb aa")]
    a=mixture.group_record(records,laws,parameters,{"bb","aaa"},219701,False,lambda:None)
    b=mixture.group_record(records,laws,parameters,{"bb","aaa"},219701,True,lambda:None)
    delta=custody.comparison.strict_compare(a,b)[0]
    assert delta<1e-9
    def state(full="POSITIVE",novel="POSITIVE",boundary="EQUIVALENT",ready=True,joint=False):
        panels={p:dict(support=dict(passes=ready),tests={name:dict(status=boundary if name=="SPAN_BOUNDED" else full if p=="FULL" else novel) for name,_,_ in CONTRASTS}) for p in PANELS}
        return {v:dict(panels=panels,generation=dict(SPAN=dict(joint=joint))) for v in VIEWS}
    expected=[(state(),"REUSED_SPAN_GAIN_BOUNDARY_EQUIVALENT_PREDICTIVE_ONLY"),
        (state(joint=True),"REUSED_SPAN_GAIN_BOUNDARY_EQUIVALENT_JOINT_ADEQUATE"),
        (state(boundary="OPEN"),"REUSED_SPAN_GAIN_BOUNDARY_OPEN_OR_CHANGED_PREDICTIVE_ONLY"),
        (state(full="NEGATIVE"),"REUSED_FRESH_PREFERRED_FULL"),
        (state(ready=False),"REUSED_UNASSESSABLE_SPAN_TRANSPORT"),
        (state(novel="OPEN"),"REUSED_OPEN_OR_MIXED")]
    for data,outcome in expected:
        assert verdict(data)==outcome
    result=dict(status="PASS",actual_source_payload_reads=0,actual_protected_payload_reads=0,
        finite_group_strings=cases,shared_component_normalized=True,redraw_counterexample_bits=shared-redrawn,
        independent_draw_cases=240,independent_draw_random_states=True,complete_group_delta=delta,
        verdict_cases=len(expected),kernel_sha256=base.sha("tools/E2197_mixture.py"))
    target=OUT+"/preparation/mixture_qualification.json"
    if (ROOT/target).exists():
        assert base.load(target)==result
    else:
        base.write(target,result)


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(actual_source_payload_reads=0,actual_protected_payload_reads=0))
    try:
        qualify()
        train = out+"/invented_train.jsonl.gz"
        with gzip.open(ROOT/train,"xb") as stream:
            for row, split, folds in previous.joint.grouped.owned_records():
                stream.write(encode(row))
        groups = [f"f{400+i}" for i in range(17)]
        grant = dict(groups=groups,pages=[g+side for g in groups for side in ("r","v")])
        for g in groups:
            split[g] = dict(split="validation",pages=[g+"r",g+"v"])
        sources = {}
        for view in VIEWS:
            path = out+"/invented_"+view+".jsonl.gz"
            with gzip.open(ROOT/path,"xb") as stream:
                for row in order.authorized.transport.transport.fake_query(view,groups):
                    stream.write(json.dumps(row,separators=(",",":")).encode()+b"\n")
            sources[view] = path,base.sha(path)
        input_order = [train,*[sources[v][0] for v in VIEWS]]
        invalid = b'{"source_index":1,"locus":"f999r.1","index":1,"page":"f999r","group":"outside","base":INVALID}\n'
        for audit in (False,True):
            try:
                adapter.ledger(invalid,grant,split,audit)
            except (AssertionError,ValueError) as error:
                assert not isinstance(error,json.JSONDecodeError)
            else:
                raise AssertionError("outside spelling parsed")
            check_input_progress(out,audit,"0"*40,input_order)
            receipt = run_once(sources,{train:base.sha(train)},grant,split,folds,out,audit,"0"*40,True)
            assert receipt["sources_consumed"]==input_order
        assert receipt["status"]=="AUDIT_PASS"
        result = base.readgz(out+"/producer.json.gz")
        assert all(z["panels"]["FULL"]["support"]["passes"] and z["panels"]["UNFAMILIAR"]["support"]["passes"]
                   for z in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),
            actual_source_payload_reads=0,actual_protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",actual_source_payload_reads=0,
        actual_protected_payload_reads=0,complete=receipt,checks=[
        "frozen E2194 parameters and same three-fold global spelling tables",
        "proper five-component group mixture, telescoping and conditional generated histories",
        "separate all-TRAIN fit table seals before either query and scope before spelling",
        "both full invented phases with supported full and unfamiliar aggregate panels"]))
    print(out+"/qualification.json")



def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    reg, grant, auth = base.load(REG), base.load(GRANT), base.load(AUTH)
    scope.check_scope(reg, grant, auth)
    assert reg["role"] == auth["role"] == TAG and reg["train_sources"] == SOURCE
    assert reg["projection"] == auth["projection"] == PACKET
    assert auth["question_item_id"] == grant["question_item_id"]
    for p, k in ((REG, "registration_sha256"), (GRANT, "standing_grant_sha256"),
                 (CODE, "code_sha256"), (PROTOCOL, "protocol_sha256"), (NEXT, "preselected_train_sha256"),
                 (TRAIN_GATE, "positive_train_gate_sha256")):
        assert auth[k] == base.sha(p)
    assert not (set(reg["bindings"]) & (set(SOURCE) | set(grant["sources"])))
    assert all(base.sha(p) == d for p, d in reg["bindings"].items())
    gate = base.load(TRAIN_GATE)
    assert gate["status"] == "CLOSED" and gate["audit"] == "PASS" and gate["outcome"] == "SPAN_BOUNDED_EQUIVALENT"
    assert gate["protected_access"] is False
    assert gate["source"]["sha256"] == next(iter(SOURCE.values()))
    assert base.load(reg["qualification"])["status"] == "PASS"
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, AUTH, PROTOCOL, CODE, NEXT):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    split, folds = setup.layout_metadata()
    assert all(split[g]["split"] == "validation" and set(split[g]["pages"]) >= {g + "r", g + "v"}
               for g in grant["groups"])
    protected = {v: (scope.val_path(v), grant["sources"][scope.val_path(v)]) for v in VIEWS}
    audit = "--audit" in sys.argv
    check_input_progress(OUT, audit, freeze, [*SOURCE, *[protected[v][0] for v in VIEWS]])
    print(json.dumps(run_once(protected, SOURCE, grant, split, folds, OUT, audit, freeze)))


if __name__ == "__main__":
    main()
