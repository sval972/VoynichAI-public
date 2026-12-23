"""Transport the fixed E2110 sign inventory and conditional order split."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2107 as custody, E2110 as prior

base, page, encode, markers = prior.base, prior.page, prior.encode, prior.markers
comparison = custody.comparison
projection, adapter, scope, setup, order = (
    custody.projection,custody.adapter,custody.scope,custody.setup,custody.order)
TAG, GRANT, SOURCE, VIEWS = custody.TAG,custody.GRANT,prior.SOURCE,prior.VIEWS
HARD_SECONDS = custody.HARD_SECONDS
OUT = "results/E2186"
REG = "data/metadata/E2186_registration.json"
AUTH = "data/metadata/E2186_standing_authority_application.json"
PROTOCOL = "experiments/E2186_REUSED_INVENTORY_ORDER_PROTOCOL.md"
NEXT = "experiments/20261118_POST_E2186_PRESELECTED_TRAIN.md"
CODE = "tools/E2186.py"
PACKET = "matched_inventory_and_order_reused_v1"
TRAIN_GATE = "data/metadata/E2110_closure.json"
PANELS = {"FULL":(300,12),"UNFAMILIAR":(150,12),"FAMILIAR":(100,12),"WITHOUT_FREE_I_E":(100,12)}


def role_model(paired, positions, stock, size, audit, budget):
    whole = prior.full_model(paired, positions, stock, size, audit)
    order_model = prior.inventory.class_model(np.log2(paired), positions, stock, audit, budget)

    def apply(word, middle, familiar):
        n, values = order_model(word, middle, familiar)
        if n == 1:
            return n, (0.,)*4
        conditional = np.array(values[2:])
        complete = whole(word, familiar)
        assert np.max(complete-conditional) < 1e-9
        return n, (*complete, *conditional)
    return apply


def fit_laws(rows, audit, budget):
    alphabet, index = prior.fixed.typed.ALPHABET, prior.fixed.typed.INDEX
    roles = defaultdict(list)
    for row in rows:
        roles[row["role"]].append(tuple(index[c] for c in row["word"]))
    stock = {w for words in roles.values() for w in words}
    models, tables = {}, {}
    for role, words in sorted(roles.items()):
        _, laws = prior.grouped.transitions(words, alphabet, audit)
        original, hybrid = prior.inventory.factor.crossed(laws, audit)
        paired = np.stack((hybrid[0], original[1]))
        positions = prior.inventory.position_fit(words, len(alphabet), audit)
        models[role] = role_model(paired, positions, stock, len(alphabet), audit, budget)
        background, widths = positions
        tables[role] = dict(transition=paired.tolist(), position_background=background.tolist(),
                            position_widths={str(k):v.tolist() for k,v in sorted(widths.items())})
        budget()
    records = sorted((r["role"],r["word"]) for r in rows)
    evidence = dict(stock_size=len(stock),role_counts={r:len(w) for r,w in roles.items()},
                    sufficient_input_sha256=sha256(encode(records)).hexdigest())
    return models, stock, evidence, tables


def fit_train(raw, grant, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    recorded = prior.grouped.input_rows(raw, entries, audit, budget)
    fits, receipts, tables = {}, {}, {}
    for view in VIEWS:
        rows = recorded[view]
        groups = sorted({r["group"] for r in rows})
        assert groups and not (set(groups) & set(grant["groups"]))
        assert all(split[g]["split"]=="train" for g in groups)
        if not owned:
            assert (len(entries[view]),len(rows)) == projection.EXPECTED["TRAIN"][view]
        models, stock, evidence, tables[view] = fit_laws(rows,audit,budget)
        assert set(models) == {"SECOND","INTERIOR","LAST"}
        fits[view] = models, stock
        receipts[view] = dict(status="SEALED_TRAIN_BEFORE_PROTECTED",groups=groups,
            lines=len(entries[view]),words=len(rows),fit=evidence,
            stock_sha256=sha256(encode(sorted(stock))).hexdigest())
        checkpoint(dict(stage="TRAIN_FIT_SEALED",view=view,words=len(rows),groups=groups))
    return fits,receipts,policy,tables


def assess(book, panel, seed, audit):
    cells = {g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n, ng = sum(r["n"] for r in cells.values()), len(cells)
    nt, gt = PANELS[panel]
    passes = n>=nt and ng>=gt
    effects = {}
    for j, name in enumerate(prior.PARTS):
        values = {}
        for g, data in cells.items():
            a,b = data["sums"][name]
            values[g] = (b-a)/data["n"]
        effects[name] = (prior.memory.infer(values,seed+j,audit,prior.MARGIN)
                         if passes else dict(status="UNASSESSABLE"))
    return dict(support=dict(slots=n,groups=ng,passes=passes),tests=effects)


def verdict(views):
    cells = [v["panels"]["UNFAMILIAR"] for v in views.values()]
    if not all(x["support"]["passes"] for x in cells):
        return "REUSED_UNASSESSABLE_UNFAMILIAR"
    statuses = {k:[x["tests"][k]["status"] for x in cells] for k in prior.PARTS}
    if all(v==["POSITIVE","POSITIVE"] for v in statuses.values()):
        return "REUSED_UNFAMILIAR_INVENTORY_AND_ORDER_GAIN"
    if statuses["ALL"]==statuses["BAG"]==["POSITIVE","POSITIVE"]:
        return "REUSED_INVENTORY_GAIN_ORDER_UNRESOLVED"
    if statuses["ALL"]==statuses["ORDER"]==["POSITIVE","POSITIVE"]:
        return "REUSED_ORDER_GAIN_INVENTORY_UNRESOLVED"
    return "REUSED_OPEN_OR_MIXED"


def evaluate(lines, coverage, fits, audit, budget, checkpoint):
    views = {}
    for vi, view in enumerate(VIEWS):
        rows = order.project(lines[view],coverage[view],audit)
        assert rows == sorted(rows,key=lambda r:(r["page"],r["source_index"],r["i"]))
        groups = defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        models, stock = fits[view]
        book = {}
        for g, group in sorted(groups.items()):
            book[g] = prior.group_record(group,models,stock,budget)
            checkpoint(dict(stage="REUSED_GROUP_COMPLETE",view=view,group=g,
                            slots=book[g]["all_words"],role=TAG))
        assert set(book)==set(groups)
        panels = {p:assess(book,p,2186000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)}
        views[view] = dict(slots=len(rows),ledger=book,panels=panels)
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
                maximum_table_delta = comparison.strict_compare(tables, base.readgz(candidate))[0]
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
        assert len(encode(result)) < 8 * 1024**2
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
    prior.qualify()
    projection.qualify()
    test_words = ("qaabdy","qabady","qadaby","qaacdy","qabedy","qaafdy","qabcdy","qacbdy")
    test_queries = ("qaabdy","qabady","qabedy","qaaedy","qaeedy")
    rows = [dict(role=r,word=w) for r in ("SECOND","INTERIOR","LAST") for w in test_words]
    index = prior.fixed.typed.INDEX
    for audit in (False,True):
        actual, stock, receipt, tables = fit_laws(rows,audit,lambda:None)
        wanted, original, prior_receipt = prior.fit(rows,audit,lambda:None)
        assert stock==original and set(tables)==set(wanted)==set(actual)
        assert all(receipt[k]==v for k,v in prior_receipt.items())
        for w in test_queries:
            word = tuple(index[c] for c in w)
            query = word, tuple(sorted(word[2:-2])), word in stock
            for r in wanted:
                assert actual[r](*query)==wanted[r](*query)
        assert not assess({},"UNFAMILIAR",2186000,audit)["support"]["passes"]
    for labels, outcome in (
        (("POSITIVE","POSITIVE","POSITIVE"),"REUSED_UNFAMILIAR_INVENTORY_AND_ORDER_GAIN"),
        (("POSITIVE","POSITIVE","EQUIVALENT"),"REUSED_INVENTORY_GAIN_ORDER_UNRESOLVED"),
        (("POSITIVE","EQUIVALENT","POSITIVE"),"REUSED_ORDER_GAIN_INVENTORY_UNRESOLVED")):
        tests = {k:dict(status=v) for k,v in zip(prior.PARTS,labels,strict=True)}
        views = {v:dict(panels=dict(UNFAMILIAR=dict(tests=tests,support=dict(passes=True)))) for v in VIEWS}
        assert verdict(views)==outcome


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(actual_source_payload_reads=0,actual_protected_payload_reads=0))
    try:
        qualify()
        train = out+"/invented_train.jsonl.gz"
        with gzip.open(ROOT/train,"xb") as stream:
            for row, split, folds in prior.grouped.owned_records():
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
        "preserved E2110 fitted probability and stock on invented familiar and unfamiliar words",
        "verified E2110 complete inventory and order probabilities and decision branches",
        "separate all-TRAIN fit table seals before either query and scope before spelling",
        "both full invented phases with primary support and audited aggregates"]))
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
    assert gate["status"] == "CLOSED" and gate["audit"] == "PASS" and gate["scientific_outcome"] == "OPEN_OR_MIXED"
    assert "Unfamiliar ALL/BAG/ORDER positive in both" in gate["scientific_summary"]
    assert gate["protected_passes"] == 0 and gate["sources"] == SOURCE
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
