"""Transport the E2101 relative reuse contrast to the exact standing EVA roster."""
from hashlib import sha256
from collections import defaultdict
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2087 as earlier, E2101 as bound

base, page, encode, markers = bound.base, bound.page, bound.encode, bound.markers
transport, order = earlier.transport, earlier.order
projection, adapter, scope, setup = transport.projection, transport.adapter, transport.scope, transport.setup
TAG, GRANT = transport.TAG, transport.GRANT
SOURCE, VIEWS = bound.SOURCE, bound.VIEWS
OUT = "results/E2102"
REG = "data/metadata/E2102_registration.json"
AUTH = "data/metadata/E2102_standing_authority_application.json"
PROTOCOL = "experiments/E2102_REUSED_RELATIVE_REUSE_BOUND_PROTOCOL.md"
NEXT = "experiments/20261117_POST_E2102_PRESELECTED_TRAIN.md"
CODE = "tools/E2102.py"
PACKET = "relative_variant_repeat_reused_v1"
TRAIN_GATE = "data/metadata/E2101_closure.json"
HARD_SECONDS = 240
MIN_GROUPS = 12


def fit_train(raw, grant, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    recorded = bound.grouped.input_rows(raw,entries,audit,budget)
    fits, receipts = {}, {}
    for v in VIEWS:
        rows=recorded[v]
        groups=sorted({r["group"] for r in rows})
        assert groups and not set(groups).intersection(grant["groups"])
        assert all(split[g]["split"]=="train" for g in groups)
        if not owned:
            assert (len(entries[v]),len(rows))==projection.EXPECTED["TRAIN"][v]
        score, evidence=bound.fitted(rows,max(len(r["word"]) for r in rows),audit,budget)
        stock={r["word"] for r in rows}
        fits[v]=(score,stock,bound.memory.neighbors(stock,audit))
        receipts[v]=dict(status="SEALED_TRAIN_BEFORE_PROTECTED",groups=groups,lines=len(entries[v]),
                         words=len(rows),fit=evidence,stock_sha256=sha256(encode(sorted(stock))).hexdigest())
        checkpoint(dict(stage="TRAIN_FIT_SEALED",view=v,words=len(rows),groups=groups))
    return fits, receipts, policy


def assess(book,scope,seed,audit):
    out=bound.assess(book,scope,seed,audit)
    support=out["support"]
    assert support["groups"]<=17 and support["passes"] is False
    support["passes"]=(support["slots"]>=500 and support["groups"]>=MIN_GROUPS and
                       support["repeat"]+support["variant"]>=35 and
                       min(support["repeat"],support["variant"])>=10 and support["event_groups"]>=12)
    if support["passes"]:
        data={g:r["scopes"][scope] for g,r in book.items() if r["scopes"][scope]["n"]}
        for i,ref in enumerate(bound.REFERENCES):
            values={g:r["sums"][ref]["effect_sum"]/r["n"] for g,r in data.items()}
            out["tests"][ref].update(bound.memory.infer(values,seed+i,audit,bound.MARGIN))
    return out


def evaluate(lines,coverage,fits,audit,budget,checkpoint):
    views={}
    for vi,v in enumerate(VIEWS):
        rows=order.project(lines[v],coverage[v],audit)
        assert rows==sorted(rows,key=lambda r:(r["page"],r["source_index"],r["i"]))
        groups=defaultdict(list)
        for row in rows:
            groups[row["group"]].append(row)
        stock_law,stock,variants=fits[v]
        book={}
        for g,material in sorted(groups.items()):
            book[g]=bound.group_record(material,stock_law,stock,variants,audit,budget)
            checkpoint(dict(stage="REUSED_GROUP_COMPLETE",view=v,group=g,slots=book[g]["all_words"],role=TAG))
        views[v]=dict(slots=len(rows),ledger=book,panels={p:assess(book,p,2102000+1000*vi+100*j,audit)
                            for j,p in enumerate(bound.SCOPES)})
    return dict(outcome="REUSED_"+bound.verdict(views),views=views,role=TAG,independent_confirmation=False)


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
            fits, receipts, policy = fit_train(markers.edits.read_archive(p, h, True),
                                              grant, split, folds, audit, budget, checkpoint, owned)
            assert set(fits) == set(VIEWS)
            seal=f"{out}/{phase}_train_seal.json"
            base.write(seal,dict(freeze=freeze,source=train,train_fit=receipts,role="DERIVED_TRAIN"))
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
    bound.qualify()
    projection.qualify()
    for audit in (False,True):
        assert assess({},"ALL",2102000,audit)["tests"]["GROUP2"]["status"]=="UNASSESSABLE"


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0, protected_payload_reads=0))
    try:
        qualify()
        train = out + "/invented_train.jsonl.gz"
        with gzip.open(ROOT / train, "xb") as stream:
            for row, split, folds in bound.event_records():
                stream.write(encode(row))
        groups = [f"f{400 + i}" for i in range(17)]
        pages = [g + side for g in groups for side in ("r", "v")]
        grant = dict(groups=groups, pages=pages)
        for g in groups:
            split[g] = dict(split="validation", pages=[g + "r", g + "v"])
        sources = {}
        for v in VIEWS:
            p = out + "/invented_" + v + ".jsonl.gz"
            with gzip.open(ROOT / p, "xb") as stream:
                for row in order.authorized.transport.transport.fake_query(v, groups):
                    if row["index"] in (2,3,4):
                        row["base"] = list("abc" if row["index"] == 2 else "dbc")
                    stream.write(json.dumps(row, separators=(",", ":")).encode() + b"\n")
            sources[v] = p, base.sha(p)
        inventory = [train, *[sources[v][0] for v in VIEWS]]
        invalid = b'{"source_index":1,"locus":"f999r.1","index":1,"page":"f999r","group":"outside","base":INVALID}\n'
        train_source = {train: base.sha(train)}
        for audit in (False, True):
            try:
                adapter.ledger(invalid, grant, split, audit)
            except (AssertionError, ValueError) as error:
                assert not isinstance(error, json.JSONDecodeError)
            else:
                raise AssertionError("outside spelling parsed")
            check_input_progress(out, audit, "0" * 40, inventory)
            receipt = run_once(sources, train_source, grant, split, folds, out, audit, "0" * 40, True)
            assert receipt["sources_consumed"] == inventory
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        for v in VIEWS:
            assert result["views"][v]["panels"]["ALL"]["support"]["passes"]
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0, protected_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0,
               protected_payload_reads=0, complete=receipt, checks=[
                   "fixed relative reuse bound, three invented sources and exact journals", "scope before spelling",
                   "original line and tail order", "fit before both queries", "known repeat and variant support"]))
    print(out + "/qualification.json")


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
    assert gate["status"] == "CLOSED" and gate["audit"] == "PASS" and gate["scientific_outcome"] == "REPEAT_ENRICHMENT_AND_SHAPE_ONLY_REJECTED"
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