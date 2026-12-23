"""Transport the frozen two-group direction comparison to the standing exposed EVA set."""
from fractions import Fraction
from hashlib import sha256
from collections import defaultdict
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
from tools import E2120 as adapter_study, E2133 as study

comparison = adapter_study.comparison

base, page, encode, markers = study.base, study.page, study.encode, study.markers
projection, adapter, scope, setup = (adapter_study.projection, adapter_study.adapter,
                                      adapter_study.scope, adapter_study.setup)
order, TAG, GRANT = adapter_study.order, adapter_study.TAG, adapter_study.GRANT
SOURCE, VIEWS = study.SOURCE, study.VIEWS
OUT = "results/E2134"
REG = "data/metadata/E2134_registration.json"
AUTH = "data/metadata/E2134_standing_authority_application.json"
PROTOCOL = "experiments/E2134_REUSED_TWO_GROUP_DIRECTION_PROTOCOL.md"
NEXT = "experiments/20261117_POST_E2134_PRESELECTED_TRAIN.md"
CODE = "tools/E2134.py"
PACKET = "two_group_direction_reused_full_word_v1"
TRAIN_GATE = "data/metadata/E2133_closure.json"
HARD_SECONDS = 240
MIN_GROUPS = 12
CAP = 48


def train_receipt(rows, fit, groups, line_count):
    return dict(status="SEALED_TRAIN_BEFORE_PROTECTED", groups=groups, lines=line_count,
                words=len(rows), cap=CAP, stock_hash=fit["stock_hash"],
                inventory_hash=fit["inventory_hash"],
                role_counts={role:sum(r["role"] == role for r in rows)
                             for role in sorted(fit["common_widths"])})


def fit_train(raw, grant, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    rows_by_view = study.grouped.input_rows(raw, entries, audit, budget)
    fits, receipts, tables = {}, {}, {}
    for view in VIEWS:
        rows = rows_by_view[view]
        groups = sorted({r["group"] for r in rows})
        assert groups and not set(groups).intersection(grant["groups"])
        assert all(split[g]["split"] == "train" for g in groups)
        if not owned:
            assert (len(entries[view]), len(rows)) == projection.EXPECTED["TRAIN"][view]
        fits[view] = study.fitted_laws(rows, CAP, audit, budget)
        forecast, novelty, info = fits[view]
        if owned and not audit:
            # The larger table leaves every old probability and category cell intact.
            small = max(len(r["word"]) for r in rows)
            original, mass, base_info = study.fitted_laws(rows, small, False, budget)
            assert small < CAP
            for role, fractions in base_info["known_fraction"].items():
                for a, b in zip(fractions, info["known_fraction"][role][:small+1], strict=True):
                    assert max(abs(x-y) for x,y in zip(a,b,strict=True)) < 1e-12
                assert abs(mass[role] - novelty[role]) < 1e-12
            for word, role in sorted({(r["word"], r["role"]) for r in rows}):
                before, after = original(word,role), forecast(word,role)
                assert before[1] == after[1]
                assert max(abs(a-b) for a,b in zip(before[0],after[0],strict=True)) < 1e-9
                assert abs(before[2]-after[2]) < 1e-9 and abs(before[3]-after[3]) < 1e-9
            budget()
        tables[view] = info
        receipts[view] = train_receipt(rows, info, groups, len(entries[view]))
        checkpoint(dict(stage="TRAIN_FIT_SEALED", view=view, words=len(rows), groups=groups))
    return fits, receipts, policy, tables


def aggregate_rows(rows):
    out = {}
    for name in study.PANELS:
        chosen = [r for r in rows if (name != "novel" or r[1]) and
                  (name != "familiar" or not r[1]) and (name != "repeats" or r[4] is not None)]
        values = {}
        if name == "novelty":
            values["COMMON"] = fsum(r[1]-r[3] for r in chosen)
        elif name == "repeats":
            for i, model in enumerate(study.MODELS):
                values[model] = fsum(r[4]-r[5][i] for r in chosen)
        else:
            for i, j in study.CONTRASTS:
                label = study.MODELS[i] + "_OVER_" + study.MODELS[j]
                values[label] = fsum(r[2][i]-r[2][j] for r in chosen)
            values["RAW_DIR_OVER_REV"] = fsum(r[6] for r in chosen)
            values["ALLOCATION_DIR_OVER_REV"] = fsum(r[7] for r in chosen)
        out[name] = dict(n=len(chosen), sums=values)
    assert out["full"]["n"] == out["novel"]["n"] + out["familiar"]["n"] == len(rows)
    return dict(panels=out, roster_sha256=sha256(encode([r[0] for r in rows])).hexdigest())


def assess(book, panel, seed, audit):
    data = {g: r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    slots, groups = sum(r["n"] for r in data.values()), len(data)
    assert groups <= 17
    required = study.PANELS[panel][0]
    passed = slots >= required and groups >= MIN_GROUPS
    margin = {"novelty":Fraction(5,100), "repeats":Fraction(5,1000)}.get(panel, study.reference.MARGIN)
    template = aggregate_rows([])["panels"][panel]["sums"]
    tests = dict.fromkeys(template, dict(status="UNASSESSABLE"))
    if passed:
        for i, metric in enumerate(template):
            samples = {}
            for g, r in data.items():
                mean = Fraction(str(r["sums"][metric])) / r["n"]
                samples[g] = [mean - study.reference.EPS, mean + study.reference.EPS]
            tests[metric] = study.spelling.estimate(samples, seed+i, audit, margin)
    return dict(support=dict(slots=slots,groups=groups,passes=passed),tests=tests)


def evaluate(lines, coverage, fits, audit, budget, checkpoint):
    views = {}
    for vi, view in enumerate(VIEWS):
        rows = [r | dict(fold=None) for r in order.project(lines[view], coverage[view], audit)]
        assert rows and max(len(r["word"]) for r in rows) <= CAP
        scored = study.category.score_rows(rows, {None:fits[view]}, budget)
        book = {}
        for group, material in sorted(scored.items()):
            book[group] = aggregate_rows(material)
            checkpoint(dict(stage="REUSED_GROUP_COMPLETE", view=view, group=group,
                            slots=book[group]["panels"]["full"]["n"], role=TAG))
        assert sum(r["panels"]["full"]["n"] for r in book.values()) == len(rows)
        views[view] = dict(slots=len(rows),ledger=book,
                           panels={p:assess(book,p,2134000+vi*1000+j*100,audit)
                                   for j,p in enumerate(study.PANELS)})
    return dict(outcome="REUSED_"+study.verdict(views), views=views,role=TAG,
                independent_confirmation=False, max_width_bound=CAP)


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
            table_path = f"{out}/{phase}_train_diagnostics.json.gz"
            assert len(encode(tables)) < 8 * 1024**2
            base.write(table_path, tables, True)
            seal = f"{out}/{phase}_train_seal.json"
            maximum_table_delta = None
            if audit:
                previous = base.load(f"{out}/producer_train_seal.json")
                candidate = f"{out}/producer_train_diagnostics.json.gz"
                assert previous["tables"] == {candidate: base.sha(candidate)}
                assert previous["freeze"] == freeze and previous["train_fit"] == receipts and previous["source"] == train
                maximum_table_delta = comparison.strict_compare(base.readgz(table_path), base.readgz(candidate))[0]
                assert maximum_table_delta < 1e-9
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
    study.qualify()
    tiny = [[("x",1,[-2.,-1.,-3.,-3.,-2.,-2.],.3,None,None,0.,-.1)],
            [("y",0,[-3.,-2.,-2.,-2.,-2.,-2.],.3,0,[.1]*6,1.,0.)]]
    records = aggregate_rows([r for part in tiny for r in part])
    panels = records["panels"]
    assert panels["full"]["n"]==2 and panels["novel"]["n"]==panels["repeats"]["n"]==1
    assert panels["full"]["sums"]["DIR_CYCLE2_OVER_REV_CYCLE2"] == 2.
    assert assess({"f-1":records},"full",2134000,True)["tests"]["DIR_CYCLE2_OVER_REV_CYCLE2"]["status"]=="UNASSESSABLE"


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0, protected_payload_reads=0))
    try:
        qualify()
        train = out + "/invented_train.jsonl.gz"
        familiar = defaultdict(set)
        with gzip.open(ROOT / train, "xb") as stream:
            for row, split, folds in study.grouped.owned_records():
                stream.write(encode(row))
                familiar[row["source"]+"_EVA"].update(row["tokens"][1:])
        groups = [f"f{400 + i}" for i in range(17)]
        grant = dict(groups=groups, pages=[g + side for g in groups for side in ("r", "v")])
        for g in groups:
            split[g] = dict(split="validation", pages=[g + "r", g + "v"])
        sources = {}
        for v in VIEWS:
            p = out + "/invented_" + v + ".jsonl.gz"
            stock = sorted(familiar[v])
            with gzip.open(ROOT / p, "xb") as stream:
                for row in order.authorized.transport.transport.fake_query(v, groups):
                    word = ("aaaaaaaaaaa" + chr(97+(row["source_index"] % 19))
                            if row["index"] % 2 else stock[row["source_index"] % len(stock)])
                    assert (word in familiar[v]) == (row["index"] % 2 == 0)
                    record = row | dict(base=list(word))
                    stream.write(json.dumps(record, separators=(",", ":")).encode() + b"\n")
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
                       for p in study.PANELS)
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0, protected_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0,
               protected_payload_reads=0, complete=receipt, checks=[
                    "exact E2133 full laws and cap-invariant conditional probabilities",
                   "scope verified before spelling, unchanged role and order projection",
                   "three invented inputs and complete journals, fit seals before either reused path",
                   "full, unfamiliar, familiar, repeat and novelty support in both invented views"]))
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
    assert gate["status"] == "CLOSED" and gate["outcome"] == "DIRECTION_REMAINS_WITH_TWO_GROUPS"
    assert gate["protected_access"] is False and {gate["source_archive"]:gate["source_sha256"]} == SOURCE
    assert gate["receipts"][-1]["status"] == "AUDIT_PASS"
    assert all(gate["views"][v]["panels"][p]["contrasts"][name][0] == "POSITIVE"
               for v in VIEWS for p in ("full","novel")
               for name in ("DIR_CYCLE2_OVER_REV_CYCLE2","DIR_CYCLE2_OVER_CAL_CLOCK"))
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
