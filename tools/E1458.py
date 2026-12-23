"""Count nonadjacent one-sign relatives under shape-matched page assignment."""
from collections import defaultdict
from fractions import Fraction
import gzip
from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1457 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1458"
REG = "data/metadata/E1458_registration.json"
CAP = prior.CAP


def shape(word):
    return len(word), word[0], word[-1]


def allocation(words, shapes, audit):
    if audit:
        positions = ((i, j) for i, j in combinations(range(len(words)), 2) if j-i >= 2)
    else:
        positions = ((i, j) for i in range(len(words)-2) for j in range(i+2, len(words)))
    totals = defaultdict(lambda: [0, 0])
    for i, j in positions:
        if abs(shapes[i][0]-shapes[j][0]) != 1:
            continue
        short, long = (i, j) if shapes[i][0] < shapes[j][0] else (j, i)
        count = totals[shapes[short], shapes[long]]
        count[0] += 1
        count[1] += prior.hit(words[short], words[long], audit)
    return totals


def prepare(frame, audit):
    pools = defaultdict(list)
    prepared = []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        words = line["line"].split(" ")[1:-1]
        shapes = [shape(word) for word in words]
        prepared.append((row, words, shapes))
        for word, key in zip(words, shapes, strict=True):
            pools[row["page"], key].append(word)
    cached = {}
    variable_groups = set()
    opportunities = observed = variable = forced_hits = forced_misses = 0
    for row, words, shapes in prepared:
        page = row["page"]
        row["cells"] = []
        for (short, long), (count, hits) in sorted(allocation(words, shapes, audit).items()):
            key = (page, short, long)
            if key not in cached:
                cached[key] = prior.expected(pools[page, short], pools[page, long], audit)
            n, d = cached[key]
            assert 0 <= n <= d
            row["cells"].append([list(short), list(long), count, hits, n, d])
            opportunities += count
            observed += hits
            if n == 0:
                assert hits == 0
                forced_misses += count
            elif n == d:
                assert hits == count
                forced_hits += count
            else:
                variable += count
                variable_groups.add(row["group"])
    assert opportunities == variable+forced_hits+forced_misses
    support = dict(lines=len(prepared), opportunities=opportunities, hits=observed, variable=variable,
                   variable_groups=len(variable_groups), forced_hits=forced_hits, forced_misses=forced_misses)
    return dict(records=[row for row, _, _ in prepared], support=support,
                passes=variable >= 150 and len(variable_groups) >= 15)


def score(data, audit, seed):
    groups = defaultdict(lambda: [0, 0, Fraction()])
    for row in data["records"]:
        for _, _, count, hits, n, d in row["cells"]:
            group = groups[row["group"]]
            group[0] += count
            group[1] += hits
            group[2] += Fraction(count*n, d)
    assert sum(row[0] for row in groups.values()) == data["support"]["opportunities"]
    assert sum(row[1] for row in groups.values()) == data["support"]["hits"]
    grouped = [dict(group=g, glyphs=count, gain_bits=float(1000*(hits-expected)))
               for g, (count, hits, expected) in sorted(groups.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return data | dict(expected_hits=float(sum(row[2] for row in groups.values())),
                       summary=sampler(grouped, seed)["summary"], scored_groups=len(grouped))


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for view in base.VIEWS:
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = prepare(frame, audit)
    if not all(v["passes"] for v in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    views = {v: score(data, audit, 1458000+i) for i, (v, data) in enumerate(views.items())}
    return dict(views=views, outcome=prior.decision([v["summary"] for v in views.values()]))


def selfcheck(audit):
    lines = ["aca aca t abaa abaa", "q aba t acba q", "q aba q", "q axa t azaa q"]
    frame = [dict(source_index=i, locus=str(i), page="p1" if i < 3 else "p2", group="g", fold=0, line=line)
             for i, line in enumerate(lines)]
    data = prepare(frame, audit)
    support = data["support"]
    assert support == dict(lines=4, opportunities=3, hits=1, variable=2, variable_groups=1,
                           forced_hits=0, forced_misses=1)
    assert not data["passes"]
    swaps = list(product(permutations(["aca", "aba", "aba"]), permutations(["abaa", "acba"])))
    for i, row in enumerate(data["records"][:2]):
        short, long, count, hits, n, d = row["cells"][0]
        assert short == [3, "a", "a"] and long == [4, "a", "a"] and count == 1 and hits == i
        direct = sum(prior.hit(a[i], b[i], not audit) for a, b in swaps)
        assert Fraction(n, d) == Fraction(direct, len(swaps)) == Fraction(5, 6)
    assert data["records"][2]["cells"] == []
    assert data["records"][3]["cells"][0][-2:] == [0, 1]
    assert allocation(["a", "ab", "b"], [(1,"a","a"), (2,"a","b"), (1,"b","b")], audit) == {}
    rows = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5,
                 cells=[[[12, "a", "y"], [13, "a", "y"], 126, 23, 12521, 59215]]*14)
            for i in range(1700)]
    fixture = dict(views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(fixture)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == fixture
    return len(raw)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == prior.previous.sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: exact labeled shuffle oracle and {owned_bytes:,}-byte owned envelope passed")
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
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))

            result = evaluate(read, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            path = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {path: base.sha(path)}
            base.near(result, base.readgz(path), "shape-conditioned page allocation")
        output = f"{OUT}/{phase}.json.gz"
        raw = encode(result)
        assert len(raw) < CAP
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        views = {v: {k: val for k, val in d.items() if k != "records"} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, archive_bytes=len(raw), sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
