"""Transport the three complete E2086 laws to the standing derived EVA scope."""
from fractions import Fraction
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
from tools import E1718 as order, E2032 as transport, E2086 as spelling

base, page, encode, markers = spelling.base, spelling.page, spelling.encode, spelling.markers
projection, adapter, scope, setup = transport.projection, transport.adapter, transport.scope, transport.setup
TAG, GRANT = transport.TAG, transport.GRANT
SOURCE, VIEWS = spelling.SOURCE, spelling.VIEWS
OUT = "results/E2087"
REG = "data/metadata/E2087_registration.json"
AUTH = "data/metadata/E2087_standing_authority_application.json"
PROTOCOL = "experiments/E2087_REUSED_MATCHED_WIDTH_TRIGRAM_PROTOCOL.md"
NEXT = "experiments/20261117_POST_E2087_PRESELECTED_TRAIN.md"
CODE = "tools/E2087.py"
PACKET = "complete_matched_width_trigram_reused_v1"
TRAIN_GATE = "data/metadata/E2086_closure.json"
WIDTH_CAP = 64
HARD_SECONDS = 240
LIMITS = {"full": (1000, 12), "novel": (150, 15), "novelty": (500, 12), "repeats": (500, 12)}


def fit_train(raw, grant, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    fits, receipts = {}, {}
    for v in VIEWS:
        rows = spelling.prior.whole.project(entries[v], audit, budget)
        groups = sorted({r["group"] for r in rows})
        assert groups and not set(groups).intersection(grant["groups"])
        assert all(split[g]["split"] == "train" for g in groups)
        assert max(len(r["word"]) for r in rows) <= WIDTH_CAP
        if not owned:
            assert (len(entries[v]), len(rows)) == projection.EXPECTED["TRAIN"][v]
        law = spelling.fitted_laws(rows, WIDTH_CAP, audit, budget)
        fits[v] = {0: law}
        receipts[v] = dict(status="SEALED_TRAIN_BEFORE_PROTECTED", groups=groups,
                           lines=len(entries[v]), words=len(rows), fit=law[-1],
                           type_hash=sha256(encode(sorted(law[1]))).hexdigest())
        checkpoint(dict(stage="TRAIN_FIT_SEALED", view=v, words=len(rows), groups=groups))
    return fits, receipts, policy


def summarize(book, panel, seed, audit):
    if panel == "novel":
        active = {g: [r for r in rows if r[1]] for g, rows in book.items()}
    elif panel == "repeats":
        active = {g: [r for r in rows if r[4] is not None] for g, rows in book.items()}
    else:
        active = book
    active = {g: rows for g, rows in active.items() if rows}
    slots, groups = sum(map(len, active.values())), len(active)
    min_slots, min_groups = LIMITS[panel]
    ok = slots >= min_slots and groups >= min_groups
    out = dict(support=dict(slots=slots, groups=groups, passes=ok), tests={})
    models = spelling.MODELS
    if panel in ("full", "novel"):
        tests = [(models[i] + "_OVER_" + models[j], 2, i, 2, j) for i, j in spelling.CONTRASTS]
        margin = spelling.reference.MARGIN
    else:
        a, b = (4, 5) if panel == "repeats" else (1, 3)
        tests = [(m, a, None, b, i) for i, m in enumerate(models)]
        margin = Fraction(5, 1000) if panel == "repeats" else Fraction(5, 100)
    for k, (name, a, i, b, j) in enumerate(tests):
        test = dict(status="UNASSESSABLE")
        if ok:
            rates = {}
            for g, rows in active.items():
                delta = fsum((r[a] if i is None else r[a][i]) - r[b][j] for r in rows)
                avg = Fraction(str(delta)) / len(rows)
                rates[g] = [avg - spelling.reference.EPS, avg + spelling.reference.EPS]
            test = spelling.estimate(rates, seed + k, audit, margin)
        out["tests"][name] = test
    return out


def evaluate(lines, coverage, fits, audit, budget, checkpoint):
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = order.project(lines[v], coverage[v], audit)
        assert max(len(r["word"]) for r in rows) <= WIDTH_CAP
        assert rows == sorted(rows, key=lambda r: (r["page"], r["source_index"], r["i"]))
        for r in rows:
            r["fold"] = 0
        book = spelling.score(rows, fits[v], budget)
        seed = 2087000 + 1000 * vi
        views[v] = dict(slots=len(rows), ledger=book, panels={
            k: summarize(book, k, seed + 100 * j, audit) for j, k in enumerate(LIMITS)})
        checkpoint(dict(stage="REUSED_TAIL_SCORING_COMPLETE", view=v, words=len(rows),
                        groups=len(book), role=TAG))
    state = spelling.verdict([q["panels"]["full"] for q in views.values()])
    return dict(outcome="REUSED_" + state, views=views, role=TAG, independent_confirmation=False)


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
            checkpoint(dict(stage="BOTH_TRAIN_FITS_SEALED", role="DERIVED_TRAIN", views=list(VIEWS)))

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
        assert not (ROOT / out / "producer_original_failure.json").exists()


def qualify():
    spelling.qualify()
    projection.qualify()
    empty = summarize({}, "full", 2087000, True)
    rows = [[str(i), 1, [-4., -2.5, -3.], [.8, .9, .7], 0, [.1, .2, .3]] for i in range(100)]
    book = {str(g): rows for g in range(17)}
    for audit in (False, True):
        result = summarize(book, "full", 2087000, audit)
        assert spelling.verdict([result] * 2) == "MATCHED_WIDTH_TRIGRAM_ADVANTAGE"
        assert spelling.verdict([empty, result]) == "UNASSESSABLE"
        assert abs(result["tests"]["TRIGRAM_OVER_BIGRAM"]["effect"]["mean"] - 1.5) < 1e-10
        assert abs(result["tests"]["TRIGRAM_OVER_CAL_CLOCK"]["effect"]["mean"] - .5) < 1e-10
        repeat = summarize(book, "repeats", 2087300, audit)
        assert repeat["tests"]["TRIGRAM"]["status"] == "NEGATIVE"
        assert abs(repeat["tests"]["TRIGRAM"]["effect"]["mean"] + .2) < 1e-10


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0, protected_payload_reads=0))
    try:
        qualify()
        train = out + "/invented_train.jsonl.gz"
        with gzip.open(ROOT / train, "xb") as stream:
            for row, split, folds in spelling.prior.whole.fixture():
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
                    if row["index"] % 3 == 0:
                        row["base"] = list("daiin")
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
            assert all(p["support"]["passes"] for p in result["views"][v]["panels"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0, protected_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0,
               protected_payload_reads=0, complete=receipt, checks=[
                   "exact fixed width, three invented sources and bounds", "scope before spelling",
                   "original line and tail order", "fit before both queries", "known and empty outcomes"]))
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
    assert gate["status"] == "CLOSED" and gate["audit"] == "PASS" and gate["transport_consideration"] is True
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
