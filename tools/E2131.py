"""Test whether reversible fragment transitions explain visible closed-path direction."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2130 as parent

cuts, grouped, position = parent.cuts, parent.grouped, parent.position
memory = parent.memory
base, page, encode, markers, fixed = parent.base, parent.page, parent.encode, parent.markers, parent.fixed
SOURCE, VIEWS, HARD_SECONDS = parent.SOURCE, parent.VIEWS, parent.HARD_SECONDS
alternate, undirected, PANELS = parent.alternate, parent.undirected, parent.PANELS
OUT = "results/E2131"
REG = "data/metadata/E2131_registration.json"
PROTOCOL = "experiments/E2131_REVERSIBLE_GROUP_DIRECTION_PROTOCOL.md"
CODE = "tools/E2131.py"
MODELS = ("POSITION", "DIR_TYPED", "REV_GROUP", "DIR_GROUP", "FAIR")
CONTRASTS = {
    "REV_GROUP_OVER_DIR_TYPED": (2, 1),
    "DIR_GROUP_OVER_REV_GROUP": (3, 2),
    "REV_GROUP_OVER_POSITION": (2, 0),
    "DIR_TYPED_OVER_POSITION": (1, 0),
    "DIR_GROUP_OVER_DIR_TYPED": (3, 1),
    "REV_GROUP_OVER_FAIR": (2, 4),
    "DIR_GROUP_OVER_FAIR": (3, 4),
    "DIR_TYPED_OVER_FAIR": (1, 4),
}


def reverse_law(joint, stops):
    weights = (joint + joint.T) * .5
    mass = weights.sum(axis=1)
    continuation = weights / mass[:, None]
    flow = mass[:, None] * continuation
    assert np.allclose(flow, flow.T, rtol=0., atol=1e-11)
    assert np.allclose(mass @ continuation, mass, rtol=0., atol=1e-11)
    return np.column_stack(((1. - stops[:, None]) * continuation, stops))


def fit_grouped(sequences, spellings, audit):
    n = len(spellings)
    start, orders = grouped.transitions(sequences, spellings, audit)
    mono = np.zeros((n + 1, n + 1), dtype=np.int64)
    for seq in sequences:
        path = (n, *seq, n)
        if audit:
            for a, b in zip(path, path[1:]):
                mono[a, b] += 1
        else:
            np.add.at(mono, (path[:-1], path[1:]), 1)
    totals = mono.sum(axis=0)
    prior = (10 * totals + 1) / (10 * totals.sum() + n + 1)
    joint = mono[:n, :n] + 20 * prior[None, :n]
    directed = orders[0, 0]
    stops = directed[:, n]
    assert np.allclose(joint / joint.sum(axis=1)[:, None],
                       directed[:, :n] / (1. - stops[:, None]), rtol=0., atol=1e-12)
    reversible = reverse_law(joint, stops)
    assert np.array_equal(reversible[:, n], stops)
    assert reversible.min() > 0. and np.max(np.abs(reversible.sum(axis=1) - 1.)) < 1e-12
    tables = np.stack((np.broadcast_to(reversible, (n + 1, n, n + 1)), orders[0]))
    return start, tables


def fit(rows, audit, budget):
    alphabet, index = fixed.typed.ALPHABET, fixed.typed.INDEX
    keys, spellings, fallback = grouped.fragment_inventory(rows, alphabet)
    assert len(keys) <= 96 and all(set(s) <= set(alphabet) for s in spellings)
    units = {u: i for i, u in enumerate(keys)}
    prefixes = {c: [j for j, s in enumerate(spellings) if s.startswith(c)] for c in alphabet}
    stock = {r["word"] for r in rows}
    by_role = defaultdict(list)
    for row in rows:
        by_role[row["role"]].append(row)
    fits = {}
    for role, items in sorted(by_role.items()):
        words = [tuple(index[c] for c in r["word"]) for r in items]
        seqs = [tuple(units[x] for x in r["units"]) for r in items]
        pos = position.position_fit(words, len(alphabet), audit)
        first, literals = grouped.transitions(words, alphabet, audit)
        fits[role] = (pos, np.log2(first), np.log2(literals[0, 0]), fit_grouped(seqs, spellings, audit))
        budget()

    def score(actual, foil, role, bounds):
        (background, widths), first, literal, atoms = fits[role]
        a, b = (tuple(index[c] for c in w) for w in (actual, foil))
        positions = widths.get(len(a))
        if positions is None:
            pos_delta = fsum(background[x] - background[y] for x, y in zip(a[2:-2], b[2:-2]))
        else:
            pos_delta = fsum(positions[i, x] - positions[i, y] for i, (x, y) in enumerate(zip(a[2:-2], b[2:-2])))
        lo, hi = bounds
        local = parent.closed_log_odds(a[lo:hi + 1], literal)

        def stopped(tape):
            return first[tape[0]] + fsum(literal[x, y] for x, y in zip(tape, (*tape[1:], len(first))))

        explicit = stopped(a) - stopped(b)
        assert abs(explicit - local) < 1e-10
        typed = explicit if audit else local
        actual_mass, actual_paths = grouped.surface(actual, *atoms, spellings, prefixes, audit)
        foil_mass, foil_paths = grouped.surface(foil, *atoms, spellings, prefixes, audit)
        rev, direct = [log2(p) - log2(q) for p, q in zip(actual_mass, foil_mass, strict=True)]
        logits = np.array((pos_delta, pos_delta + typed, pos_delta + rev, pos_delta + direct, 0.))
        bits = -np.logaddexp2(0., -logits)
        assert np.all(np.isfinite(bits)) and bits[-1] == -1.
        hits = np.where(logits > 1e-10, 1., np.where(logits < -1e-10, 0., .5))
        return tuple(bits), tuple(hits), (actual_paths, foil_paths)

    evidence = dict(
        roles={k: len(v) for k, v in by_role.items()}, inventory_size=len(keys),
        inventory_hash=sha256(encode(list(zip(keys, spellings, strict=True)))).hexdigest(),
        literal_fallback=sorted(fallback), stock_hash=sha256(encode(sorted(stock))).hexdigest())
    return score, stock, evidence


def measure(rows,scorer,stock,audit,budget):
    sums=defaultdict(list)
    census=Counter()
    proof=sha256()
    paths=Counter()
    for i,r in enumerate(rows):
        if i%128==0:
            budget()
        word=r["word"]
        other,anchors,status=alternate(word)
        census[status]+=1
        if other is None:
            continue
        assert alternate(other)==(word,anchors,status)
        lo,hi=anchors
        assert (word[:2],word[-2:])==(other[:2],other[-2:])
        assert word[:lo+1]==other[:lo+1] and word[hi:]==other[hi:] and word[lo]==word[hi]
        assert Counter(word)==Counter(other) and undirected(word)==undirected(other)
        bits,hits,counts=scorer(word,other,r["role"],anchors)
        paths.update(dict(actual_multi=int(counts[0]>1), foil_multi=int(counts[1]>1), unequal=int(counts[0]!=counts[1])))
        item=(bits,hits)
        sums["FULL"].append(item)
        known=(word in stock,other in stock)
        if known[0]==known[1]:
            sums["MATCHED_STOCK"].append(item)
        if not any(known):
            sums["UNFAMILIAR"].append(item)
        proof.update(encode([r["locus"],r["i"],len(word),anchors,known,
            sha256(encode(sorted((word,other)))).hexdigest()]))
    assert sum(census.values())==len(rows)
    out={}
    for panel in PANELS:
        t=sums[panel]
        out[panel]=dict(n=len(t),scores=[fsum(z[0][i] for z in t) for i in range(len(MODELS))],
                          hits=[fsum(z[1][i] for z in t) for i in range(len(MODELS))])
    assert census["mobile"]==out["FULL"]["n"]
    return dict(panels=out,census={k:census[k] for k in ("short","no_repeat","palindromic","mobile")},
                words=len(rows),identity_sha256=proof.hexdigest(),path_audit=dict(paths))


def assess(book,panel,seed,audit):
    known={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n,groups=sum(z["n"] for z in known.values()),len(known)
    minimum,mingroups=PANELS[panel]
    supported=n>=minimum and groups>=mingroups
    tests={}
    for j,(name,(i,k)) in enumerate(CONTRASTS.items()):
        score={g:(r["scores"][i]-r["scores"][k])/r["n"] for g,r in known.items()}
        tests[name]=memory.infer(score,seed+j,audit,cuts.MARGIN) if supported else dict(status="UNASSESSABLE")
    acc=[fsum(r["hits"][i]/r["n"] for r in known.values())/groups for i in range(len(MODELS))] if groups else []
    return dict(support=dict(slots=n,groups=groups,passes=supported),tests=tests,accuracy=acc)


def verdict(views):
    tests = [v["panels"]["FULL"]["tests"] for v in views.values()]

    def statuses(name):
        return tuple(t[name]["status"] for t in tests)

    main = statuses("REV_GROUP_OVER_DIR_TYPED")
    positive = ("POSITIVE",) * 2
    if "UNASSESSABLE" in main:
        return "UNASSESSABLE"
    if main == ("NEGATIVE",) * 2 and statuses("DIR_TYPED_OVER_POSITION") == positive:
        return "TYPED_DIRECTION_BEATS_REVERSIBLE_GROUPING"
    if statuses("REV_GROUP_OVER_POSITION") == positive:
        if main == positive:
            return "REVERSIBLE_GROUPING_FAVORED"
        if main == ("EQUIVALENT",) * 2:
            return "REVERSIBLE_GROUPING_SUFFICIENT"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=recorded[v]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for h in range(5):
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            model,stock,evidence=fit(build,audit,budget)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=evidence)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=measure(groups[g],model,stock,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["census"]["mobile"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2131000+1000*vi+100*j,audit)
                             for j,p in enumerate(PANELS)},ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    parent.qualify()
    actual, foil = "qabcay", "qacbay"
    for use_group in (False, True):
        parts = tuple("abcqy") + (("bc",) if use_group else ())
        n = len(parts)
        raw = np.ones((n, n))
        stops = np.linspace(.1, .4, n)
        law = reverse_law(raw, stops)
        start = np.full(n, 1/n)
        tables = np.broadcast_to(law, (2, n+1, n, n+1))
        starts = {c: [i for i, part in enumerate(parts) if part.startswith(c)] for c in "abcqy"}

        def paths(word):
            if not word:
                yield ()
            for i, part in enumerate(parts):
                if word.startswith(part):
                    for tail in paths(word[len(part):]):
                        yield (i, *tail)

        def explicit(tape):
            return start[tape[0]] * prod(law[i, j] for i, j in zip(tape, (*tape[1:], n)))

        outcomes = []
        for word in (actual, foil):
            expected = list(paths(word))
            masses = [grouped.surface(word, start, tables, parts, starts, audit) for audit in (False, True)]
            for (left, right), count in masses:
                assert count == len(expected) and left == right
                assert abs(left - fsum(map(explicit, expected))) < 1e-14
            outcomes.append(masses[0][0][0])
        if use_group:
            assert outcomes[0] > outcomes[1]
        else:
            assert abs(outcomes[0] - outcomes[1]) < 1e-14
    assert assess({}, "FULL", 2131000, True)["tests"]["REV_GROUP_OVER_DIR_TYPED"]["status"] == "UNASSESSABLE"
    cases = [
        ("POSITIVE", "POSITIVE", "OPEN", "REVERSIBLE_GROUPING_FAVORED"),
        ("EQUIVALENT", "POSITIVE", "OPEN", "REVERSIBLE_GROUPING_SUFFICIENT"),
        ("NEGATIVE", "OPEN", "POSITIVE", "TYPED_DIRECTION_BEATS_REVERSIBLE_GROUPING"),
        ("EQUIVALENT", "OPEN", "OPEN", "OPEN_OR_MIXED"),
        ("UNASSESSABLE", "OPEN", "OPEN", "UNASSESSABLE"),
    ]
    for main, rev, typed, decision in cases:
        tests = {key: dict(status=status) for key, status in
                 zip(("REV_GROUP_OVER_DIR_TYPED", "REV_GROUP_OVER_POSITION", "DIR_TYPED_OVER_POSITION"),
                     (main, rev, typed), strict=True)}
        assert verdict({v: dict(panels={"FULL": dict(tests=tests)}) for v in VIEWS}) == decision


def owned_records():
    for row, split, folds in parent.owned_records():
        units = list(row["units"])
        spans = list(row["spans"])
        for i, word in enumerate(row["tokens"]):
            if "bc" not in word or not (i % 2):
                continue
            at = word.index("bc")
            old_spans = spans[i]
            if len(old_spans) != len(word):
                continue
            spans[i] = old_spans[:at] + [dict(start=at, end=at+2, code="Za", rule_line=1)] + old_spans[at+2:]
            units[i] = [p["code"] for p in spans[i]]
        yield row | dict(units=units, spans=spans), split, folds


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
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL",))
                   for v in result["views"].values())
        assert all(v["panels"]["MATCHED_STOCK"]["support"]["slots"] > 0 for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["parent closed-path fixtures and exact typed products",
                     "detailed balance, variable stop and brute path enumeration",
                     "oriented fragment sufficiency fixture, all verdicts and both invented routes"]))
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
