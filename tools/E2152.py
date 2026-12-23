"""Compare matched-pair triple preferences across same-width editorial changes."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2099 as historical, E2149 as bridge, E2150 as symmetric, E2151 as asymmetric

base, page, encode = historical.base, historical.page, historical.encode
intervention, memory = historical.intervention, historical.memory
SOURCE = historical.SOURCE
HARD_SECONDS = 240
OUT = "results/E2152"
REG = "data/metadata/E2152_registration.json"
PROTOCOL = "experiments/E2152_HISTORICAL_MATCHED_PAIR_DIRECTION_PROTOCOL.md"
CODE = "tools/E2152.py"
CAP = 96
ITERATIONS = 8192
MODELS = ("DIR_ASYM", "CORE_ASYM", "PAIR_ASYM", "DIR_SYMM", "CORE_SYMM")
CONTRASTS = {"DIRECTION_ASYM": (0, 1), "CORE_OVER_PAIR_ASYM": (1, 2), "DIRECTION_SYMM": (3, 4)}
DIAGNOSTICS = ("ASYM_MINUS_SYMM", "REVERSAL_ODD", "REVERSAL_EVEN")
PANELS = {"EDITED": (500, 50), "STABLE_ENDS": (150, 20)}
MARGIN = .02


def match_flow(raw, target, audit, budget):
    """Scale each pivot independently and stop updating it once certified."""
    fitted = np.empty_like(raw)
    tolerance = asymmetric.FIT_RELATIVE_TOLERANCE
    for b in range(len(target)):
        rows, cols = target[:, b], target[b, :]
        matrix = raw[:, b, :]
        assert matrix.min() > 0 and min(rows.min(), cols.min()) > 0
        if audit:
            source = np.log(matrix)
            rlog, clog = np.log(rows), np.log(cols)
            v = np.zeros_like(cols)
        else:
            work = matrix.copy()
        for step in range(ITERATIONS):
            if audit:
                u = rlog - np.logaddexp.reduce(source + v[None, :], axis=1)
                v = clog - np.logaddexp.reduce(source + u[:, None], axis=0)
                work = np.exp(source + u[:, None] + v[None, :])
            else:
                work *= (rows / work.sum(axis=1))[:, None]
                work *= (cols / work.sum(axis=0))[None, :]
            rerr = np.max(np.abs(work.sum(axis=1) / rows - 1.))
            cerr = np.max(np.abs(work.sum(axis=0) / cols - 1.))
            if max(rerr, cerr) <= tolerance * .9:
                break
            if step % 128 == 0:
                budget()
        else:
            raise ArithmeticError("Historical pivot did not attain shared pair margins")
        fitted[:, b, :] = work
    return fitted


def project(actual, edges, audit, budget):
    minimum, amount = bridge.balanced_completion(actual, audit)
    prior, strength = bridge.symmetric_prior(edges)
    raw = actual + strength * prior
    core = (raw + raw.transpose(2, 1, 0)) * .5
    target = (minimum + strength * prior).sum(axis=2)
    target /= fsum(map(float, target.ravel()))
    assert np.max(np.abs(target.sum(axis=0) - target.sum(axis=1))) < 1e-12
    equal = (target + target.T) * .5
    d = match_flow(raw, target, audit, budget)
    r = match_flow(core, target, audit, budget)
    product = target[:, :, None] * target[None, :, :] / target.sum(axis=0)[None, :, None]
    ds = match_flow(raw, equal, audit, budget)
    rs = match_flow(core, equal, audit, budget)
    skew = asymmetric.induced_skew_error(r)
    assert skew < 1e-10
    n = len(target)
    uniform = np.full((n + 1, n, n + 1), 1. / (n + 1))
    flows = (d, r, product, ds, rs)
    sources = (raw, core, None, raw, core)
    margins = (target, target, target, equal, equal)
    log_scores, certificates = {}, {}
    for i, model in enumerate(MODELS):
        # Use the shared flow certificate. The dummy stop plays no role in scoring.
        law, cert = symmetric.certified_law(flows[i], sources[i], margins[i], uniform, i == 4)
        weights = law[:n, :, :n] / (1. - law[:n, :, n, None])
        assert np.max(np.abs(weights.sum(axis=2) - 1.)) < 1e-12
        log_scores[model] = np.log2(weights)
        certificates[model] = cert
        budget()
    assert np.max(np.abs(log_scores["PAIR_ASYM"] - log_scores["PAIR_ASYM"][:1])) < 1e-10
    return log_scores, dict(completion=amount, actual_open=int(actual.sum()), adjacent=int(edges.sum()),
        prior_mass=strength, target=target.tolist(), asymmetry=float(.5*np.abs(target-target.T).sum()),
        induced_skew_error=skew, certificates=certificates)


def score_ids(ids, log_scores, audit):
    if audit:
        result = tuple(fsum(float(log_scores[k][a, b, c])
                           for a, b, c in zip(ids, ids[1:], ids[2:])) for k in MODELS)
        opposite = fsum(float(log_scores["DIR_ASYM"][c, b, a] - log_scores["CORE_ASYM"][c, b, a])
                        for a, b, c in zip(ids, ids[1:], ids[2:]))
    else:
        a = np.asarray(ids, dtype=np.intp)
        result = tuple(float(log_scores[k][a[:-2], a[1:-1], a[2:]].sum()) for k in MODELS)
        opposite = float((log_scores["DIR_ASYM"][a[2:], a[1:-1], a[:-2]] -
                          log_scores["CORE_ASYM"][a[2:], a[1:-1], a[:-2]]).sum())
    direction = result[0] - result[1]
    odd = (direction - opposite) * .5
    return (*result, direction - (result[3] - result[4]), odd, direction - odd)


def fit(rosters, train, audit, budget):
    pooled = {}
    for p in train:
        for _, _, role, a, b in rosters[p]:
            pooled.setdefault(role, []).extend((a, b))
    laws, mappings, metadata = {}, {}, {}
    for role, words in sorted(pooled.items()):
        literal = Counter(c for word in words for c in word)
        alphabet = sorted(literal, key=lambda c: (-literal[c], ord(c)))[:CAP - 1]
        mapping = {c: i for i, c in enumerate(alphabet)}
        outside = len(mapping)
        encoded = [tuple(mapping.get(c, outside) for c in word) for word in words]
        actual, edges = bridge.open_counts(encoded, outside + 1, audit)
        laws[role], info = project(actual, edges, audit, budget)
        mappings[role] = mapping
        metadata[role] = dict(**info, alphabet_size=len(alphabet), literal_size=len(literal),
            alphabet_sha256=sha256(encode(alphabet)).hexdigest(), training_versions=len(words),
            outside_occurrences=sum(n for c, n in literal.items() if c not in mapping))

    @lru_cache(maxsize=14000)
    def score(word, role):
        ids = tuple(mappings[role][c] for c in word)
        return score_ids(ids, laws[role], audit)

    return score, mappings, metadata


def edit_page(rows, score, mappings, budget):
    counts = Counter(dict(scored=len(rows)))
    points = {k: [] for k in PANELS}
    proof = sha256()
    for i, (start, ident, role, before, after) in enumerate(rows):
        assert len(before) == len(after)
        if i % 128 == 0:
            budget()
        if before == after:
            counts["untreated"] += 1
            continue
        counts["treated"] += 1
        keep = role in mappings and all(c in mappings[role] for c in before + after)
        if len(before) < 3:
            counts["too_short"] += 1
        elif not keep:
            counts["outside"] += 1
        else:
            counts["edited"] += 1
            pair = score(before, role), score(after, role)
            ends = before[0] == after[0] and before[-1] == after[-1]
            points["EDITED"].append(pair)
            if ends:
                counts["stable_ends"] += 1
                points["STABLE_ENDS"].append(pair)
            proof.update(encode([start, ident, role, len(before), ends]))
    assert counts["treated"] == counts["edited"] + counts["outside"] + counts["too_short"]
    assert counts["scored"] == counts["untreated"] + counts["treated"]
    width = len(MODELS) + len(DIAGNOSTICS)
    panels = {k: dict(n=len(pairs), before=[fsum(r[0][i] for r in pairs) for i in range(width)],
                      after=[fsum(r[1][i] for r in pairs) for i in range(width)])
              for k, pairs in points.items()}
    return dict(counts=dict(counts), panels=panels, eligible_sha256=proof.hexdigest())


def assess(book, panel, seed, audit):
    active = {p: r["panels"][panel] for p, r in book.items() if r["panels"][panel]["n"]}
    n = sum(r["n"] for r in active.values())
    n_min, g_min = PANELS[panel]
    valid = n >= n_min and len(active) >= g_min
    tests = {}
    indexes = {k: (i, None) for i, k in enumerate(DIAGNOSTICS, len(MODELS))}
    for j, (key, (plus, minus)) in enumerate((CONTRASTS | indexes).items()):
        def level(row, version):
            totals = row[version]
            return (totals[plus] - (totals[minus] if minus is not None else 0.)) / row["n"]
        before = {p: level(r, "before") for p, r in active.items()}
        after = {p: level(r, "after") for p, r in active.items()}
        delta = {p: after[p] - t for p, t in before.items()}
        effect = memory.infer(delta, seed + j, audit, MARGIN) if valid else dict(status="UNASSESSABLE")
        tests[key] = dict(test=effect, before=fsum(before.values())/len(active) if active else None,
                          after=fsum(after.values())/len(active) if active else None)
    return dict(support=dict(slots=n, groups=len(active), passes=valid), tests=tests)


def evaluate(raw, audit, budget, checkpoint, owned):
    rosters, inventories, census, unassigned = historical.intake(raw, audit, checkpoint, owned)
    eligible = {p for p, slots in rosters.items() if slots}
    order = sorted(eligible, key=lambda p: (sha256(encode(p)).hexdigest(), p))
    folds = [order[i::5] for i in range(5)]
    assert all(folds)
    book, fits = {}, {}
    for i, held in enumerate(folds):
        train = sorted(eligible - set(held))
        scorer, mappings, evidence = fit(rosters, train, audit, budget)
        size = sum(len(rosters[p]) for p in train)
        fits[str(i)] = dict(train=train, held=sorted(held), train_slots=size, roles=evidence)
        checkpoint(dict(stage="FIT_SEALED", fold=i, train_slots=size))
        for p in sorted(held):
            assert p not in book
            book[p] = edit_page(rosters[p], scorer, mappings, budget)
            checkpoint(dict(stage="PAGE_COMPLETE", page=p, n=book[p]["counts"].get("edited", 0)))
    assert set(book) == eligible
    panels = {k: assess(book, k, 2152000 + 100*i, audit) for i, k in enumerate(PANELS)}
    outcome = panels["EDITED"]["tests"]["DIRECTION_ASYM"]["test"]["status"]
    return dict(outcome=outcome, panels=panels, fits=fits, ledger=book, page_inventories=inventories,
                census=census, unassigned=unassigned, protected_access=False)


def qualify():
    asymmetric.qualify()
    planted = np.arange(27, dtype=float).reshape((3, 3, 3)) / 10.
    zeros = np.zeros_like(planted)
    for audit in (False, True):
        laws = {k: zeros for k in MODELS}
        laws["DIR_ASYM"] = planted
        a = score_ids((0, 1, 2, 2), laws, audit)
        b = score_ids((2, 2, 1, 0), laws, audit)
        assert abs(a[6] + b[6]) < 1e-12 and abs(a[7] - b[7]) < 1e-12
        assert abs(a[6] + a[7] - a[0]) < 1e-12 and abs(a[6]) > .1
        assert score_ids((0, 1), laws, audit) == (0.,)*8
        mapped = {c: i for i,c in enumerate("abc")}
        rows = [(0,"e0","I","abc","acc"), (1,"e1","I","bac","bcc"),
                (2,"e2","I","ábc","abc"), (3,"e3","I","ab","ac"), (4,"e4","I","abc","abc")]
        def score(word, _):
            return score_ids(tuple(mapped[c] for c in word), laws, audit)
        card = edit_page(rows, score, {"I": mapped}, lambda: None)
        assert card["counts"] == dict(scored=5,treated=4,edited=2,stable_ends=2,outside=1,too_short=1,untreated=1)
        assert card["panels"]["EDITED"] == card["panels"]["STABLE_ENDS"]
        assert not assess({"example":card}, "EDITED", 2152000, audit)["support"]["passes"]


def verify_producer_receipt(out,freeze,expected):
    receipt=base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"]==freeze and receipt["status"]=="COMPLETE"
    assert receipt["sources_consumed"]==[expected]
    payload=f"{out}/producer.json.gz"
    assert receipt["outputs"]=={payload:base.sha(payload)}
    assert not (ROOT/out/"producer_original_failure.json").exists()


def run_once(path, digest, out, audit, freeze, owned=False):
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
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E013_PAIRED_ONLY"))
            consumed.append(path)
            raw = intervention.previous.archive.read(path,digest)
            result = evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise




def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        path=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as f:
            for r in historical.fixture():
                f.write(encode(r))
        digest=base.sha(path)
        run_once(path,digest,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        a=base.readgz(out+"/producer.json.gz")
        assert a["panels"]["EDITED"]["support"]["passes"] and a["census"]["excluded"]==248
        assert a["census"]["width_changing"]==124*70
        assert len(a["ledger"])==124
        assert a["panels"]["STABLE_ENDS"]["support"]["passes"]
        assert all(len(fit["roles"]) for fit in a["fits"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact pair margins and positive literal continuation support",
            "paired known interventions and planted reciprocal orientation components",
            "full paired archive, untouched wider expansions and original accepted line gaps"]))
    print(out+"/qualification.json")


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
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
