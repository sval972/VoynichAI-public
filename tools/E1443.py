"""Score role assignment of endpoint-matched label and prose words."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from heapq import nsmallest
import json
from math import prod
from pathlib import Path
from string import ascii_letters
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1416 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1443"
REG = "data/metadata/E1443_registration.json"
MANIFEST = "results/E368/report_artifact_manifest.json"
CAP = 8*1024**2
VIEWS = ("ZL", "IT")
ROLES = ("LABEL", "PROSE")
TYPES = {"LABEL": {"L0", "L1", "Lz"}, "PROSE": {"P0", "P1"}}
ALPHABET = frozenset(ascii_letters)


def path(view):
    return f"results/E368/v1/{view}_all_surface_nodes.jsonl.gz"


def sources():
    manifest = base.load(MANIFEST)
    assert manifest["status"] == "pass"
    exposure = base.load("data/metadata/E368_TRAIN_exposure.json")
    assert exposure["no_protected_content"] and exposure["reused_exploratory_TRAIN"]
    exact = {path(v): manifest["hashes"][path(v)] for v in VIEWS}
    return {phase: exact for phase in ("producer", "auditor")}


def project(nodes, view, split, folds):
    cells, seen, tokens = defaultdict(lambda: {r: [] for r in ROLES}), set(), set()
    total, eligible, role_slots = Counter(), Counter(), Counter()
    for node in nodes:
        token = node["token"]
        assert token and token not in tokens
        tokens.add(token)
        count = Counter()
        for row in node["incidence"]:
            role, group, page = row["role"], row["physical_group"], row["page"]
            locus, index = row["locus_id"], row["token_index"]
            key = locus, index
            assert row["source_id"] == view and row["token"] == token and key not in seen
            assert row["locus_type"] in TYPES[role] and split[group]["split"] == "train" and page in split[group]["pages"]
            assert type(index) is int and index >= 0
            seen.add(key)
            count[role] += 1
            keep_role = row["complete_single_label"] if role == "LABEL" else index == 0
            if keep_role:
                assert index == 0
                role_slots[role] += 1
                if len(token) >= 3 and set(token) <= ALPHABET:
                    cell = page, len(token), token[0], token[-1]
                    rank = sha256(f"{view}:{locus}:{index}".encode()).digest()
                    cells[cell][role].append((rank, key, token, group, folds[group]))
                    eligible[role] += 1
        assert all(count[r] == node[r.lower()+"_occurrences"] for r in ROLES)
        total.update(count)
    return cells, dict(total=total, role_slots=role_slots, eligible=eligible, types=len(tokens))


def pairs(cells, audit):
    matched = []
    for cell, donors in sorted(cells.items()):
        n = min(len(donors[r]) for r in ROLES)
        if n:
            selected = [nsmallest(n, donors[r]) if audit else sorted(donors[r])[:n] for r in ROLES]
            for a, b in zip(*selected, strict=True):
                assert a[3:] == b[3:]
                matched.append((cell, a, b))
    return matched


def contexts(word):
    return [((word[j-1], min(3, j)), word[j]) for j in range(1, len(word)-1)]


def count(matched):
    table = defaultdict(Counter)
    for _, a, b in matched:
        for role, record in zip(ROLES, (a, b), strict=True):
            for cell, u in contexts(record[2]):
                for key in ((), cell, (role, cell)):
                    table[key][u] += 1
    return table


def fit(matched, audit):
    if audit:
        full = count(matched)
        held = [count(m for m in matched if m[1][-1] == fold) for fold in range(5)]
        return [{k: c-part.get(k, Counter()) for k, c in full.items()} for part in held]
    return [count(m for m in matched if m[1][-1] != fold) for fold in range(5)]


def word_probability(table, word, role, audit):
    ratio = Fraction if audit else lambda x, y: x/y
    overall = table.get((), Counter())
    size = 2*sum(overall.values())+len(ALPHABET)
    probabilities = []
    for cell, u in contexts(word):
        p = ratio(2*overall[u]+1, size)
        for key in (cell, (role, cell)):
            counts = table.get(key, Counter())
            p = (counts[u]+8*p)/(sum(counts.values())+8)
        probabilities.append(p)
    return prod(probabilities)


def choice(table, a, b, audit):
    def mass(x, y):
        return word_probability(table, x, "LABEL", audit)*word_probability(table, y, "PROSE", audit)
    observed, swapped = mass(a, b), mass(b, a)
    return observed/(observed+swapped)


def analyze(nodes, view, split, folds, expected, audit, seed):
    cells, population = project(nodes, view, split, folds)
    assert population["total"] == expected["role_occurrences"] and population["types"] == expected["all_types"]
    matched = pairs(cells, audit)
    tables = fit(matched, audit)
    groups, identities = defaultdict(list), set()
    nonidentical, records, distinctions = [], [], Counter()
    for cell, a, b in matched:
        _, la, label, group, fold = a
        _, pr, prose, _, _ = b
        assert la != pr and not identities.intersection((la, pr))
        identities.update((la, pr))
        if label != prose:
            nonidentical.append(group)
        p = choice(tables[fold], label, prose, audit)
        gain = prior.prior.log_ratio(p, Fraction(1, 2) if audit else .5, audit)
        groups[group].append(gain)
        distinctions["ties" if abs(float(p)-.5) < 1e-12 else "correct" if p > .5 else "incorrect"] += 1
        records.append([group, fold, *cell, list(la), list(pr), label != prose, gain])
    support = dict(pairs=len(matched), groups=len(groups), pages=len({c[0] for c, _, _ in matched}),
                   nonidentical=len(nonidentical), nonidentical_groups=len(set(nonidentical)))
    passes = len(matched) >= 40 and len(groups) >= 8 and len(nonidentical) >= 25 and len(set(nonidentical)) >= 6
    data = dict(records=records, population=population, support=support, passes=passes, distinctions=dict(distinctions))
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=g, glyphs=len(rows), gain_bits=prior.group_total(rows))
                       for g, rows in sorted(groups.items())], seed)["summary"]
    return data | dict(summary=summary)


def evaluate(read, phase, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    expected = base.load("results/E368/v1/summary.json")["cohorts"]
    views = {}
    for i, view in enumerate(VIEWS):
        nodes = read(path(view))
        views[view] = analyze(nodes, view, split, folds, expected[view], audit, 1443000+i)
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    stats = [d["summary"] for d in views.values()]
    if all(s["mean"] > .01 and s["low"] > 0 for s in stats):
        outcome = "ROLE_GAIN"
    elif all(s["mean"] < -.01 and s["high"] < 0 for s in stats):
        outcome = "SHARED_GAIN"
    elif all(s["low"] >= -.02 and s["high"] <= .02 for s in stats):
        outcome = "SMALL_GAP"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    def node(word, role, index, page, locus):
        row = dict(source_id="IT", token=word, role=role, physical_group="f1", page=page,
                   locus_type="Lz" if role == "LABEL" else "P0", locus_id=locus, token_index=index,
                   complete_single_label=role == "LABEL")
        return dict(token=word, incidence=[row], label_occurrences=int(role == "LABEL"),
                    prose_occurrences=int(role == "PROSE"))

    sample = [node("abk", "LABEL", 0, "f1r", "a"), node("aok", "PROSE", 0, "f1r", "b"),
              node("auk", "PROSE", 0, "f1v", "c"), node("axk", "PROSE", 1, "f1r", "d"),
              node("akb", "PROSE", 0, "f1r", "e")]
    cells, population = project(sample, "IT", {"f1": dict(split="train", pages=["f1r", "f1v"])}, {"f1": 0})
    matched = pairs(cells, audit)
    assert len(matched) == 1 and population["eligible"] == {"LABEL": 1, "PROSE": 3}
    cell, a, b = matched[0]
    assert cell == ("f1r", 3, "a", "k") and (a[1], b[1]) == (("a", 0), ("b", 0))
    tables = fit(matched, audit)
    assert not any(tables[0].values()) and choice(tables[0], "abk", "aok", audit) == .5
    x, y = choice(tables[1], "abk", "aok", audit), choice(tables[1], "aok", "abk", audit)
    assert x > .5 and abs(float(x+y)-1) < 1e-12


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: sealed role, side matching and assignment normalization checked")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path, digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return [json.loads(line) for line in archive.read_once(path, allowed[path], cap=CAP).splitlines()]
            result = evaluate(read, phase, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "label prose role assignment")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        views = {v: {k: val for k, val in d.items() if k not in ("records", "donor_sizes")}
                 for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",
                   dict(error_type=type(error).__name__, error=str(error),
                        sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
