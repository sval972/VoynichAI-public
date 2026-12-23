"""Test minimum fragment compatibility after exchanging fixed-width entire words."""
from collections import defaultdict, Counter
from itertools import combinations
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2119 as cuts, E2124 as fragments

fixed, grouped, memory = cuts.fixed, cuts.grouped, cuts.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
OUT = "results/E2125"
REG = "data/metadata/E2125_registration.json"
PROTOCOL = "experiments/E2125_ORDER_FRAGMENT_COMPATIBILITY_PROTOCOL.md"
CODE = "tools/E2125.py"
PANELS = {"JOINT_WIDTH": (150, 20), "QY_MATCHED": (100, 15), "END_MATCHED": (100, 15)}
ORDER_MARGIN = .02


def swapped(words, first, second, audit):
    a,b = words[first],words[second]
    assert first < second and len(a)==len(b) and a!=b
    if audit:
        altered = (*words[:first], b, *words[first+1:second], a, *words[second+1:])
    else:
        altered = list(words)
        altered[first],altered[second] = altered[second],altered[first]
    assert Counter(altered)==Counter(words) and len(words)==len(altered)
    assert all(len(w)==len(v) for w,v in zip(words,altered,strict=True))
    return altered


def measure(rows, model, audit, budget):
    _, cover, _ = model
    by_line = defaultdict(list)
    for r in rows:
        by_line[r["locus"]].append(r)
    total = {p:Counter() for p in PANELS}
    identities = sha256()
    census = Counter()
    for locus,batch in sorted(by_line.items()):
        budget()
        ordered = sorted(batch,key=lambda r:r["i"])
        assert [r["i"] for r in ordered]==list(range(1,len(ordered)+1))
        words = [r["word"] for r in ordered]
        tape = "".join(words)
        forced = sum(cover(w)[-1] for w in words)
        real = forced-cover(tape)[-1]
        assert real>=0
        census.update(lines=1, original_incompatible=int(bool(real)))
        cells = defaultdict(list)
        for index,r in enumerate(ordered):
            if r["role"]=="INTERIOR":
                cells[len(r["word"]),len(r["units"])].append(index)
        per_line = Counter()
        for key, indices in sorted(cells.items()):
            for first,second in combinations(indices,2):
                a,b=words[first],words[second]
                census["available_pairs"] += 1
                if a==b:
                    census["unchanged_pairs"] += 1
                    continue
                assert key==(len(a),len(ordered[first]["units"]))==(len(b),len(ordered[second]["units"]))
                alternative = "".join(swapped(words,first,second,audit))
                simulated = forced-cover(alternative)[-1]
                assert simulated >= 0 and len(alternative)==len(tape) and alternative!=tape
                qy=(a.startswith("q"),a.endswith("y"))==(b.startswith("q"),b.endswith("y"))
                ends=(a[0],a[-1])==(b[0],b[-1])
                assert not ends or qy
                panels=("JOINT_WIDTH",)
                if qy:
                    panels+=("QY_MATCHED",)
                if ends:
                    panels+=("END_MATCHED",)
                for panel in panels:
                    per_line[panel] += 1
                    total[panel].update(n=1,real_incompatible=int(bool(real)),swap_incompatible=int(bool(simulated)),
                                        directional=int(bool(real)!=bool(simulated)),real_extra=real,swap_extra=simulated,
                                        swapped_only=int(not real and simulated>0),real_only=int(real>0 and not simulated),
                                        both=int(real>0 and simulated>0))
                identities.update(encode([locus,first,second,len(tape),key,real,simulated,qy,ends]))
        for p in per_line:
            total[p]["lines"] += 1
    fields=("n","lines","real_incompatible","swap_incompatible","directional","real_extra","swap_extra",
            "swapped_only","real_only","both")
    assert census["available_pairs"]==census["unchanged_pairs"]+total["JOINT_WIDTH"]["n"]
    return dict(words=len(rows),census={k:census[k] for k in
                ("lines","original_incompatible","available_pairs","unchanged_pairs")},
                panels={p:{k:d[k] for k in fields} for p,d in total.items()},identity_sha256=identities.hexdigest())


def assess(book,panel,seed,audit):
    active={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    totals=Counter()
    for d in active.values():
        totals.update(d)
    n, groups = totals["n"],len(active)
    nmin,gmin = PANELS[panel]
    support = n>=nmin and groups>=gmin
    scores = {g:(r["swap_incompatible"]-r["real_incompatible"])/r["n"] for g,r in active.items()}
    effects = memory.infer(scores,seed,audit,ORDER_MARGIN) if support else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n,groups=groups,passes=support),counts=dict(totals),effect=effects)


def verdict(views):
    status = tuple(v["panels"]["JOINT_WIDTH"]["effect"]["status"] for v in views.values())
    if "UNASSESSABLE" in status:
        return "UNASSESSABLE"
    return {("POSITIVE",)*2:"RECORDED_ORDER_COMPATIBILITY_GAIN",
            ("NEGATIVE",)*2:"EXCHANGED_ORDER_COMPATIBILITY_GAIN",
            ("EQUIVALENT",)*2:"FRAGMENT_COMPATIBILITY_ORDER_EQUIVALENT"}.get(status,"OPEN_OR_MIXED")


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=recorded[v]
        assert len(rows)==(5000,12676)[vi]
        ids=sorted({r["fold"] for r in rows})
        assert len(ids)==5
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for h in ids:
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            model,evidence=fragments.fit(build,audit)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=evidence)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=measure(groups[g],model,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["panels"]["JOINT_WIDTH"]["n"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2125000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from tools.E2121 import assemble,buckets
    dictionary=buckets({"a","b","c","ab"})
    words=("cc","ba","ca")
    fixed_cover=sum(assemble(w,dictionary)[-1] for w in words)
    observed="".join(words)
    for audit in (False,True):
        other="".join(swapped(words,0,2,audit))
        assert observed=="ccbaca" and other=="cabacc"
        assert fixed_cover-assemble(observed,dictionary)[-1]==0
        assert fixed_cover-assemble(other,dictionary)[-1]==1
        assert swapped(swapped(words,0,2,audit),0,2,audit)==(words if audit else list(words))
        zero=assess({},"JOINT_WIDTH",2125000,audit)
        assert zero["effect"]["status"]=="UNASSESSABLE"
        for x in ("POSITIVE","NEGATIVE","EQUIVALENT","OPEN","UNASSESSABLE"):
            panel=dict(panels={"JOINT_WIDTH":dict(effect=dict(status=x))})
            assert verdict({v:panel for v in VIEWS}) in (
                "RECORDED_ORDER_COMPATIBILITY_GAIN","EXCHANGED_ORDER_COMPATIBILITY_GAIN",
                "FRAGMENT_COMPATIBILITY_ORDER_EQUIVALENT","OPEN_OR_MIXED","UNASSESSABLE")


def verify_producer_receipt(out, freeze, expected_path):
    fixed.verify_producer_receipt(out, freeze, expected_path)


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
        assert len(encode(result)) < 8 * 1024**2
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
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("JOINT_WIDTH",))
                   for v in result["views"].values())
        assert all(v["panels"]["QY_MATCHED"]["support"]["slots"] > 0 for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["both complete word orders at exact typed and canonical widths",
                     "independent minimum covers and whole word inventory conservation",
                     "planted ordering conflict, exchanged parity and full invented routes"]))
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
