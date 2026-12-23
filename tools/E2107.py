"""Transport E2105's fixed-end literal interior contrast to the exact standing EVA roster."""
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
from tools import E1491 as comparison, E2102 as earlier, E2105 as interior

base, page, encode, markers = interior.base, interior.page, interior.encode, interior.markers
transport, order = earlier.transport, earlier.order
projection, adapter, scope, setup = earlier.projection, earlier.adapter, earlier.scope, earlier.setup
TAG, GRANT = transport.TAG, transport.GRANT
SOURCE, VIEWS = interior.SOURCE, interior.VIEWS
OUT = "results/E2107"
REG = "data/metadata/E2107_registration.json"
AUTH = "data/metadata/E2107_standing_authority_application.json"
PROTOCOL = "experiments/E2107_REUSED_FIXED_TWO_SIGN_ENDS_PROTOCOL.md"
NEXT = "experiments/20261117_POST_E2107_PRESELECTED_TRAIN.md"
CODE = "tools/E2107.py"
PACKET = "fixed_two_sign_ends_reused_v1"
TRAIN_GATE = "data/metadata/E2105_closure.json"
HARD_SECONDS = 240
MIN_GROUPS = 12


def fit_laws(rows, audit, budget):
    stock = {r["word"] for r in rows}
    cells = interior.known_cells(stock)
    alphabet, index = interior.typed.ALPHABET, interior.typed.INDEX
    by_role = defaultdict(list)
    for row in rows:
        by_role[row["role"]].append(tuple(index[c] for c in row["word"]))
    models, tables = {}, {}
    for role, words in sorted(by_role.items()):
        _, laws = interior.grouped.transitions(words, alphabet, audit)
        models[role] = interior.fit_role(laws, cells, stock, index, audit)
        tables[role] = laws.tolist()
        budget()
    evidence = dict(stock_size=len(stock), end_class_count=len(cells),
                    role_counts={r: len(w) for r, w in by_role.items()})
    return models, stock, evidence, tables


def fit_train(raw, grant, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    recorded = interior.grouped.input_rows(raw, entries, audit, budget)
    fits, receipts, tables = {}, {}, {}
    for v in VIEWS:
        rows = recorded[v]
        groups = sorted({r["group"] for r in rows})
        assert groups and not set(groups).intersection(grant["groups"])
        assert all(split[g]["split"] == "train" for g in groups)
        if not owned:
            assert (len(entries[v]), len(rows)) == projection.EXPECTED["TRAIN"][v]
        models, stock, evidence, tables[v] = fit_laws(rows, audit, budget)
        fits[v] = models, stock
        receipts[v] = dict(status="SEALED_TRAIN_BEFORE_PROTECTED", groups=groups, lines=len(entries[v]),
                           words=len(rows), fit=evidence, stock_sha256=sha256(encode(sorted(stock))).hexdigest())
        checkpoint(dict(stage="TRAIN_FIT_SEALED", view=v, words=len(rows), groups=groups))
    return fits, receipts, policy, tables


def assess(book, panel, seed, audit):
    result = interior.assess(book, panel, seed, audit)
    if panel != "FULL":
        return result
    support = result["support"]
    assert support["groups"] <= 17 and support["passes"] is False
    support["passes"] = support["slots"] >= interior.LIMITS["FULL"][0] and support["groups"] >= MIN_GROUPS
    if support["passes"]:
        cells = {g: r["panels"][panel] for g, r in book.items() if r["panels"][panel]["n"]}
        for j, key in enumerate(interior.PARTS):
            values = {g: (r["sums"][key][1] - r["sums"][key][0]) / r["n"] for g, r in cells.items()}
            result["tests"][key] = interior.memory.infer(values, seed+j, audit, interior.MARGIN)
    return result


def evaluate(lines, coverage, fits, audit, budget, checkpoint):
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = order.project(lines[v], coverage[v], audit)
        assert rows == sorted(rows, key=lambda r: (r["page"], r["source_index"], r["i"]))
        groups = defaultdict(list)
        for row in rows:
            groups[row["group"]].append(row)
        models, stock = fits[v]
        book = {}
        for group, material in sorted(groups.items()):
            book[group] = interior.group_record(material, models, stock, budget)
            checkpoint(dict(stage="REUSED_GROUP_COMPLETE", view=v, group=group,
                            slots=book[group]["all_words"], role=TAG))
        views[v] = dict(slots=len(rows), ledger=book, panels={
            panel: assess(book, panel, 2107000+1000*vi+100*j, audit)
            for j, panel in enumerate(interior.PANELS)})
    return dict(outcome="REUSED_"+interior.verdict(views), views=views, role=TAG, independent_confirmation=False)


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
    interior.qualify()
    projection.qualify()
    for audit in (False, True):
        assert assess({}, "FULL", 2107000, audit)["tests"]["full"]["status"] == "UNASSESSABLE"
        rows = [dict(word=w, role="interior") for w in ("qabcdy", "qabbdy", "qabdyy", "qaccdy")]
        models, stock, evidence, tables = fit_laws(rows, audit, lambda: None)
        assert set(tables) == {"interior"}
        ref, ref_stock, ref_evidence = interior.fit(rows, audit, lambda: None)
        assert stock == ref_stock
        assert all(evidence[k] == v for k, v in ref_evidence.items())
        for word in ("qabcdy", "qabeey"):
            assert models["interior"](word) == ref["interior"](word)


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0, protected_payload_reads=0))
    try:
        qualify()
        train = out + "/invented_train.jsonl.gz"
        with gzip.open(ROOT / train, "xb") as stream:
            for row, split, folds in interior.grouped.owned_records():
                stream.write(encode(row))
        groups = [f"f{400 + i}" for i in range(17)]
        grant = dict(groups=groups, pages=[g + side for g in groups for side in ("r", "v")])
        for g in groups:
            split[g] = dict(split="validation", pages=[g + "r", g + "v"])
        sources = {}
        for v in VIEWS:
            p = out + "/invented_" + v + ".jsonl.gz"
            with gzip.open(ROOT / p, "xb") as stream:
                for row in order.authorized.transport.transport.fake_query(v, groups):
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
            assert all(result["views"][v]["panels"][p]["support"]["passes"]
                       for p in ("FULL", "UNFAMILIAR", "REMAINDER"))
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0, protected_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0,
               protected_payload_reads=0, complete=receipt, checks=[
                   "exact E2105 fits and probabilities", "scope before spelling", "same original order and role",
                   "three invented inputs and journals", "sealed role tables before either query",
                   "full, unfamiliar and remainder support with paired audit"]))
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
    assert gate["status"] == "CLOSED" and gate["audit"] == "PASS" and gate["scientific_outcome"] == "LONGER_CONTEXT_INSIDE_FIXED_ENDS"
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
