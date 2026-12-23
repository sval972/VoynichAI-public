"""Test the same reversible direction restriction under two matched fragment dictionaries."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2132 as parent, E2133 as stationary, E2136 as dictionary

grouped, category = parent.grouped, parent.category

spelling = grouped.spelling
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
reference = grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2137"
REG = "data/metadata/E2137_registration.json"
PROTOCOL = "experiments/E2137_DIRECTION_ACROSS_DICTIONARIES_PROTOCOL.md"
CODE = "tools/E2137.py"
HARD_SECONDS = 240
MODELS = ("FREQ_REV", "FREQ_DIR", "DOC_REV", "DOC_DIR", "FREQ_ORIGINAL", "DOC_ORIGINAL", "CAL_CLOCK")
PANELS = category.PANELS
CONTRASTS = ((1,0), (3,2), (1,6), (3,6), (0,6), (2,6),
             (1,4), (3,5), (5,4), (4,6), (5,6))


def fitted_laws(build, prepared, cap, audit, budget):
    typed, stock, typed_novel, typed_info = spelling.fitted_laws(build, cap, audit, budget)
    seqs, prefixes, parse_info = dictionary.fit_parses(build,prepared,audit,budget)
    all_widths, params, certificates = {}, {}, {}
    for role in typed_info["widths"]:
        fits, widths, originals = [], [], []
        proofs = {}
        for history, paths, atoms in zip(("frequency","documented"),seqs[role][:2],prepared,strict=True):
            start, original = grouped.transitions(paths,atoms,audit)
            laws, proofs[history] = stationary.stationary_laws(paths,original[1],audit)
            widths.extend(grouped.output_width(start,l,atoms,cap,audit).tolist() for l in laws)
            originals.append(grouped.output_width(start,original[1],atoms,cap,audit).tolist())
            fits.append((start,laws,np.stack((original[1],original[1]))))
        all_widths[role] = [*widths,*originals]
        params[role]=fits
        certificates[role]=proofs
        budget()

    @lru_cache(maxsize=20000)
    def raw_bits(word, role):
        fitted, originals = [], []
        for (start,cyclic,base),atoms,index in zip(params[role],prepared,prefixes[:2],strict=True):
            mass,paths=grouped.surface(word,start,cyclic,atoms,index,audit)
            (same,confirm),count=grouped.surface(word,start,base,atoms,index,audit)
            assert paths==count and same==confirm
            fitted.extend(mass)
            originals.append(same)
        raw=(*fitted,*originals)
        n = len(word)
        common = log2(typed_info["widths"][role][2][n])
        group_bits = tuple(common + log2(p / widths[n])
                           for p, widths in zip(raw, all_widths[role], strict=True))
        _, _, clock = typed(word, role)
        assert max(*group_bits, clock) <= common + 1e-9
        return (*group_bits, clock)

    by_width = defaultdict(list)
    for word in sorted(stock):
        by_width[len(word)].append(word)
    assert max(by_width) <= cap
    known, common_novel = {}, {}
    for role, widths in typed_info["widths"].items():
        total = widths[2]
        cells = known[role] = [(0.,)*len(MODELS)]
        for n in range(1, cap + 1):
            strings = by_width[n]
            rows = [raw_bits(word, role) for word in strings]
            if audit:
                seen = [fsum(2.**r[i] for r in rows) / total[n] for i in range(len(MODELS))]
            else:
                width_log = log2(total[n])
                seen = [fsum(2.**(r[i] - width_log) for r in rows) for i in range(len(MODELS))]
            cells.append(category.category_fractions(seen, len(grouped.ALPHABET)**n, len(strings)))
        new = 1. - fsum(p[-1]*w for p, w in zip(cells, total, strict=True))
        assert 0. < new < 1. and abs(new - typed_novel[role][2]) < 1e-10
        common_novel[role] = new
        budget()

    @lru_cache(maxsize=20000)
    def predict(word, role):
        raw = raw_bits(word, role)
        n = len(word)
        unfamiliar = word not in stock
        width_log = log2(typed_info["widths"][role][2][n])
        scores, move = parent.equalize(raw, known[role][n], unfamiliar, width_log)
        return scores, int(unfamiliar), raw[1] - raw[0], move

    meta = dict(group_widths=all_widths, common_widths={r:w[2] for r,w in typed_info["widths"].items()},
                known_fraction=known, common_novel=common_novel,
                stock_hash=sha256(encode(sorted(stock))).hexdigest(), parsing=parse_info,stationarity=certificates,
                stock_sizes={str(n):len(by_width[n]) for n in range(1,cap+1)})
    return predict, common_novel, meta


def assess(book, panel, seed, audit):
    def keep(row):
        if panel == "novel":
            return row[1] == 1
        if panel == "familiar":
            return row[1] == 0
        return panel != "repeats" or row[4] is not None

    data = {g: [r for r in rows if keep(r)] for g, rows in book.items()}
    data = {g: rows for g, rows in data.items() if rows}
    slots, groups = sum(map(len, data.values())), len(data)
    s, g = PANELS[panel]
    ok = slots >= s and groups >= g
    if panel == "novelty":
        keys = [("COMMON", lambda row: row[1] - row[3])]
        margin = Fraction(5, 100)
    elif panel == "repeats":
        keys = [(m, lambda row, i=i: row[4] - row[5][i]) for i, m in enumerate(MODELS)]
        margin = Fraction(5, 1000)
    else:
        keys = [(MODELS[i] + "_OVER_" + MODELS[j], lambda row, i=i, j=j: row[2][i] - row[2][j])
                for i, j in CONTRASTS]
        keys += [("RAW_FREQUENCY_DIRECTION", lambda row: row[6]),
                 ("ALLOCATION_FREQUENCY_DIRECTION", lambda row: row[7])]
        keys.append(("DIRECTION_INTERACTION",lambda r:(r[2][3]-r[2][2])-(r[2][1]-r[2][0])))
        margin = reference.MARGIN
    tests = {}
    for i, (m, metric) in enumerate(keys):
        tests[m] = dict(status="UNASSESSABLE")
        if ok:
            sums = {}
            for g, rows in data.items():
                delta = Fraction(str(fsum(map(metric, rows)))) / len(rows)
                sums[g] = [delta - reference.EPS, delta + reference.EPS]
            tests[m] = spelling.estimate(sums, seed + i, audit, margin)
    return dict(support=dict(slots=slots, groups=groups, passes=ok), tests=tests)


def verdict(views):
    if any(not fit["dictionary"]["passes"] for view in views.values() for fit in view["fits"].values()):
        return "UNASSESSABLE_DICTIONARY_SEPARATION"
    tests=[r["panels"][p]["tests"] for r in views.values() for p in ("full","novel")]

    def status(name):
        return [t[name]["status"] for t in tests]

    freq=status("FREQ_DIR_OVER_FREQ_REV")
    doc=status("DOC_DIR_OVER_DOC_REV")
    if "UNASSESSABLE" in freq+doc:
        return "UNASSESSABLE"
    positive=["POSITIVE"]*4
    frequency=freq==positive and status("FREQ_DIR_OVER_CAL_CLOCK")==positive
    documented=doc==positive and status("DOC_DIR_OVER_CAL_CLOCK")==positive
    if frequency and documented:
        return "DIRECTION_SUPPORTED_ACROSS_DICTIONARIES"
    interaction=status("DIRECTION_INTERACTION")
    no_gain={"NEGATIVE","EQUIVALENT"}
    if documented and set(freq)<=no_gain and status("FREQ_REV_OVER_CAL_CLOCK")==positive and interaction==positive:
        return "DOCUMENTED_DIRECTION_SPECIFIC"
    if frequency and set(doc)<=no_gain and status("DOC_REV_OVER_CAL_CLOCK")==positive and interaction==["NEGATIVE"]*4:
        return "FREQUENCY_DIRECTION_SPECIFIC"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    originals = grouped.input_rows(raw,entries,audit,budget)
    for_view, views = {}, {}
    for vi,view in enumerate(VIEWS):
        rows=originals[view]
        assert len(rows)==(5000,12676)[vi]
        cap=max(len(r["word"]) for r in rows)
        groups={r["group"] for r in rows}
        fits, plans = {}, {}
        for fold in range(5):
            build=[r for r in rows if r["fold"]!=fold]
            fitting={r["group"] for r in build}
            held={g for g in groups if folds[g]==fold}
            assert not fitting&held and fitting|held==groups
            matrix, detail=dictionary.prepare(build,audit,budget)
            plans[fold]=(build,matrix)
            fits[str(fold)]=dict(train=sorted(fitting),held=sorted(held),train_slots=len(build),dictionary=detail)
            checkpoint(dict(stage="FITTING_DICTIONARY_CHECKED",view=view,fold=fold,
                            replaced=detail["replaced"],passes=detail["passes"]))
        for_view[view]=plans
        views[view]=dict(slots=len(rows),max_width=cap,fits=fits,panels={},ledger={})

    if all(fit["dictionary"]["passes"] for r in views.values() for fit in r["fits"].values()):
        for vi,view in enumerate(VIEWS):
            material=views[view]
            fitted={}
            for fold,(build,matrix) in for_view[view].items():
                fitted[fold]=fitted_laws(build,matrix,material["max_width"],audit,budget)
                material["fits"][str(fold)]["fit"]=fitted[fold][-1]
                checkpoint(dict(stage="FIT_COMPLETE",view=view,fold=fold))
            book=category.score_rows(originals[view],fitted,budget)
            material["ledger"]=book
            material["panels"]={p:assess(book,p,2137000+1000*vi+100*i,audit)
                                for i,p in enumerate(PANELS)}
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    dictionary.qualify()
    stationary.qualify()
    no=dict(fits={"0":dict(dictionary=dict(passes=False))})
    assert verdict({"invented":no})=="UNASSESSABLE_DICTIONARY_SEPARATION"
    labels=("FREQ_DIR_OVER_FREQ_REV","DOC_DIR_OVER_DOC_REV","FREQ_DIR_OVER_CAL_CLOCK",
            "DOC_DIR_OVER_CAL_CLOCK","FREQ_REV_OVER_CAL_CLOCK","DOC_REV_OVER_CAL_CLOCK",
            "DIRECTION_INTERACTION")
    cases=[
        (("POSITIVE",)*7,"DIRECTION_SUPPORTED_ACROSS_DICTIONARIES"),
        (("EQUIVALENT","POSITIVE","OPEN","POSITIVE","POSITIVE","OPEN","POSITIVE"),"DOCUMENTED_DIRECTION_SPECIFIC"),
        (("POSITIVE","NEGATIVE","POSITIVE","OPEN","OPEN","POSITIVE","NEGATIVE"),"FREQUENCY_DIRECTION_SPECIFIC"),
        (("POSITIVE","POSITIVE","OPEN","POSITIVE","OPEN","OPEN","OPEN"),"OPEN_OR_MIXED"),
        (("UNASSESSABLE","POSITIVE","OPEN","POSITIVE","OPEN","OPEN","OPEN"),"UNASSESSABLE")
    ]
    for statuses,answer in cases:
        tests={k:dict(status=s) for k,s in zip(labels,statuses,strict=True)}
        a={v:dict(fits={"0":dict(dictionary=dict(passes=True))},
                  panels={p:dict(tests=tests) for p in ("full","novel")}) for v in VIEWS}
        assert verdict(a)==answer


def verify_producer_receipt(out, freeze, expected_path):
    spelling.verify_producer_receipt(out, freeze, expected_path)


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 12 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in grouped.owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert len(result["views"])==2
        for view in result["views"].values():
            assert view["panels"] and all(p["support"]["passes"] for p in view["panels"].values())
            assert all(f["dictionary"]["passes"] for f in view["fits"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["matched dictionaries and exact lexical shortest-parse ties",
                     "stationary flow and planted reverse-path likelihood controls",
                     "factorial verdict cases, exact common budgets and both full invented phases"]))
    print(out + "/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
