"""Predict ordered middles when their sign inventories and positions are supplied."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import comb, fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2108 as factor

fixed, grouped, memory = factor.fixed, factor.grouped, factor.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
MARGIN = fixed.MARGIN
OUT = "results/E2109"
REG = "data/metadata/E2109_registration.json"
PROTOCOL = "experiments/E2109_INVENTORY_POSITION_PROTOCOL.md"
CODE = "tools/E2109.py"
PANELS = {"FULL":(300,20), "UNFAMILIAR":(150,15), "FAMILIAR":(150,15), "WITHOUT_FREE_I_E":(150,15)}
MODELS = ("UNIFORM", "POSITION", "POSITION_SHORT", "POSITION_LONG")
CONTRASTS = {"LONGER_CHOICE":(3,2), "SHORT_OVER_POSITION":(2,1), "POSITION_OVER_UNIFORM":(1,0),
             "LONG_OVER_POSITION":(3,1)}
MAX_ORDERS = 4096


def permutations_count(middle):
    result, available = 1, len(middle)
    for n in Counter(middle).values():
        result *= comb(available, n)
        available -= n
    return result


def multiset_orders(middle, audit):
    if audit:
        order = list(middle)
        while True:
            yield tuple(order)
            pivot = len(order) - 2
            while pivot >= 0 and order[pivot] >= order[pivot+1]:
                pivot -= 1
            if pivot < 0:
                return
            successor = len(order) - 1
            while order[successor] <= order[pivot]:
                successor -= 1
            order[pivot], order[successor] = order[successor], order[pivot]
            order[pivot+1:] = reversed(order[pivot+1:])
    else:
        available = Counter(middle)
        keys = tuple(available)
        order = []

        def visit():
            if len(order) == len(middle):
                yield tuple(order)
                return
            for key in keys:
                if available[key]:
                    available[key] -= 1
                    order.append(key)
                    yield from visit()
                    order.pop()
                    available[key] += 1
        yield from visit()


def position_fit(words, alphabet_size, audit):
    counts = defaultdict(list)
    for word in words:
        if len(word) >= 6:
            counts[len(word)].append(word[2:-2])
    flat = [c for values in counts.values() for row in values for c in row]
    background = (np.bincount(flat, minlength=alphabet_size)+1)/(len(flat)+alphabet_size) if flat else (
        np.full(alphabet_size, 1/alphabet_size))
    by_width = {}
    for width, rows in counts.items():
        values = np.array(rows, dtype=np.intp)
        if audit:
            tally = np.stack([np.bincount(col, minlength=alphabet_size) for col in values.T])
        else:
            tally = np.zeros((width-4, alphabet_size), dtype=np.int64)
            np.add.at(tally, (np.arange(width-4)[None,:], values), 1)
        p = (tally+20*background)/(len(rows)+20)
        assert np.max(np.abs(p.sum(axis=1)-1.)) < 1e-12
        by_width[width] = np.log2(p)
    return np.log2(background), by_width


def class_model(logt, logp, stock, audit, budget):
    background, widths = logp

    def weights(words):
        width = words.shape[1]
        middle = words[:,2:-2]
        pos = widths.get(width)
        position = (background[middle] if pos is None else pos[np.arange(width-4)[None,:],middle])
        edges = logt[:,words[:,:-2],words[:,1:-1],words[:,2:]]
        if audit:
            position, edges = position[:,::-1], edges[:,:,::-1]
        position = position.sum(axis=1)
        short, long = edges.sum(axis=2)
        return np.column_stack((np.zeros(len(words)), position, position+short, position+long))

    @lru_cache(maxsize=12000)
    def partition(prefix, middle, suffix):
        budget()
        n = permutations_count(middle)
        assert 1 <= n <= MAX_ORDERS
        words = [prefix+p+suffix for p in multiset_orders(middle, audit)]
        assert len(words) == n and len(set(words)) == n
        known = np.array([w in stock for w in words])
        scores = weights(np.array(words, dtype=np.intp))
        result = []
        for mask in (~known, known):
            bits = scores[mask]
            if not len(bits):
                result.append((0, None))
                continue
            maximum = bits.max(axis=0)
            probabilities = np.exp2(bits-maximum)
            total = np.array([fsum(col) for col in probabilities.T]) if audit else probabilities.sum(axis=0)
            result.append((len(bits), maximum+np.log2(total)))
        assert sum(r[0] for r in result) == n
        return result

    def score(word, middle, familiar):
        n, total = partition(word[:2], middle, word[-2:])[familiar]
        assert n and familiar == (word in stock)
        raw = weights(np.array([word], dtype=np.intp))[0]
        values = raw-total
        assert np.max(values) <= 1e-9 and abs(values[0]+log2(n)) < 1e-12
        if n == 1:
            assert np.max(np.abs(values)) < 1e-9
            return n, (0.,)*4
        return n, tuple(min(0., x) for x in values)
    return score


def fit(rows, audit, budget):
    alphabet, index = fixed.typed.ALPHABET, fixed.typed.INDEX
    stock = {tuple(index[c] for c in row["word"]) for row in rows}
    by_role = defaultdict(list)
    for row in rows:
        by_role[row["role"]].append(tuple(index[c] for c in row["word"]))
    models, counts = {}, {}
    for role, words in sorted(by_role.items()):
        _, laws = grouped.transitions(words, alphabet, audit)
        direct, hybrids = factor.crossed(laws, audit)
        # Both models use longer continuation. Only the conditional choice row changes.
        short_long = np.stack((hybrids[0], direct[1]))
        position = position_fit(words, len(alphabet), audit)
        models[role] = class_model(np.log2(short_long), position, stock, audit, budget)
        counts[role] = len(words)
        budget()
    evidence = dict(stock_size=len(stock), role_counts=counts)
    return models, stock, evidence


def group_record(rows, models, stock, budget):
    index = fixed.typed.INDEX
    counts = dict(short=0, invariant=0, capped=0, singleton=0, informative=0,
                  unfamiliar=0, familiar=0, without_free_i_e=0)
    records = defaultdict(list)
    identity = sha256()
    for j, row in enumerate(rows):
        if j % 256 == 0:
            budget()
        word = row["word"]
        if len(word) < 6:
            counts["short"] += 1
            continue
        typed = tuple(index[c] for c in word)
        middle = tuple(sorted(typed[2:-2]))
        alternatives = permutations_count(middle)
        if alternatives == 1:
            counts["invariant"] += 1
            continue
        if alternatives > MAX_ORDERS:
            counts["capped"] += 1
            continue
        known = typed in stock
        n, scores = models[row["role"]](typed, middle, known)
        if n == 1:
            counts["singleton"] += 1
            continue
        panel = "FAMILIAR" if known else "UNFAMILIAR"
        simple = set(word[2:-2]).isdisjoint({"i", "e"})
        counts[panel.lower()] += 1
        counts["informative"] += 1
        records["FULL"].append(scores)
        records[panel].append(scores)
        if simple:
            counts["without_free_i_e"] += 1
            records["WITHOUT_FREE_I_E"].append(scores)
        identity.update(encode([row["locus"],row["i"],row["role"],sha256(encode(word)).hexdigest(),
                                n, alternatives, known, simple]))
    keys = ("short", "invariant", "capped", "singleton", "informative")
    assert sum(counts[k] for k in keys) == len(rows)
    assert counts["familiar"]+counts["unfamiliar"] == counts["informative"]
    result = {p:dict(n=len(records[p]),sums=[fsum(z[j] for z in records[p]) for j in range(len(MODELS))])
              for p in PANELS}
    return dict(panels=result, counts=counts, all_words=len(rows), identity_sha256=identity.hexdigest())


def assess(book, panel, seed, audit):
    cells = {g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    slots, groups = sum(r["n"] for r in cells.values()), len(cells)
    nt, gt = PANELS[panel]
    supported = slots >= nt and groups >= gt
    tests = {}
    for j, (name, (plus, minus)) in enumerate(CONTRASTS.items()):
        values = {g:(r["sums"][plus]-r["sums"][minus])/r["n"] for g,r in cells.items()}
        tests[name] = memory.infer(values, seed+j, audit, MARGIN) if supported else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=slots, groups=groups, passes=supported), tests=tests)


def verdict(views):
    status = tuple(v["panels"]["FULL"]["tests"]["LONGER_CHOICE"]["status"] for v in views.values())
    if "UNASSESSABLE" in status:
        return "UNASSESSABLE"
    if status == ("POSITIVE",)*2:
        return "ORDER_CONTRIBUTION_AT_FIXED_INVENTORY_AND_POSITION"
    if status == ("NEGATIVE",)*2:
        return "SHORT_CHOICE_FAVORED"
    return "PRACTICAL_PARITY" if status == ("EQUIVALENT",)*2 else "OPEN_OR_MIXED"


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
            models,stock,evidence=fit(build,audit,budget)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=evidence,
                              stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=group_record(groups[g],models,stock,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["counts"]["informative"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2109000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)
def qualify():
    from itertools import permutations

    free = (0,0,1,1)
    expected = sorted(set(permutations(free)))
    assert permutations_count(free) == len(expected) == 6
    assert permutations_count(tuple(range(10))) > MAX_ORDERS
    assert all(list(multiset_orders(free,audit)) == expected for audit in (False,True))
    prefix, suffix = (0,1),(1,0)
    candidates = [prefix+m+suffix for m in expected]
    stock = {candidates[0], candidates[2], candidates[-1]}
    short = np.tile([0.3,0.3,0.4], (3,2,1))
    long = np.array([[[0.2,0.5,0.3],[0.3,0.4,0.3]],
                     [[0.1,0.4,0.5],[0.3,0.6,0.1]],
                     [[0.5,0.3,0.2],[0.4,0.1,0.5]]])
    def direct(word, model, position, logs):
        pos = prod(2**position[i,c] for i,c in enumerate(word[2:-2]))
        if model==0:
            return 1.
        if model==1:
            return pos
        return pos*prod(2**logs[model-2,a,b,c] for a,b,c in zip(word,word[1:],word[2:]))
    for audit in (False, True):
        logs = np.log2(np.stack((short,long)))
        position = position_fit(candidates[:3], 2, audit)
        score = class_model(logs, position, stock, audit, lambda: None)
        values = {}
        for word in candidates:
            keep = [w for w in candidates if (w in stock)==(word in stock)]
            n, actual = score(word, free, word in stock)
            assert n == len(keep) == 3
            values[word] = actual
            for k,x in enumerate(actual):
                fitp = position[1][len(word)]
                want = direct(word,k,fitp,logs)/fsum(direct(w,k,fitp,logs) for w in keep)
                assert abs(2**x-want) < 1e-13
        for k in range(len(MODELS)):
            assert abs(fsum(2**values[w][k] for w in stock)-1) < 1e-13
            assert abs(fsum(2**values[w][k] for w in candidates if w not in stock)-1) < 1e-13
        assert any(abs(z[3]-z[2]) > .1 for z in values.values())
        prob = assess({}, "FULL", 2109000, audit)
        assert prob["tests"]["LONGER_CHOICE"]["status"] == "UNASSESSABLE"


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
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL","UNFAMILIAR"))
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["unique repeated-sign permutation enumeration and independent exhaustive masses",
                     "position, stock and inventory held fixed for both choice models",
                     "full invented distinct physical fit/assessment groups"]))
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
