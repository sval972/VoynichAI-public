"""Test a stationary shared-state constraint on role contrasts of distinct lines."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import comb, lcm
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2013 as paired

base, page, encode, ref, markers = paired.base, paired.page, paired.encode, paired.ref, paired.markers
SOURCE, VIEWS, Q = paired.SOURCE, paired.VIEWS, paired.Q
OUT = "results/E2014"
REG = "data/metadata/E2014_registration.json"
PROTOCOL = "experiments/E2014_ROLE_CENTERED_LINE_PROTOCOL.md"
CODE = "tools/E2014.py"
HARD_SECONDS = 600


def line_inputs(rows):
    by_line = defaultdict(lambda: [[], [], []])
    for row in rows:
        by_line[row.line][row.cell[1]].append(row)
    return {line: roles for line, roles in sorted(by_line.items())
            if len(roles[0]) == len(roles[2]) == 1 and roles[1]}


def dot(a, b):
    return sum(value * b.get(word, 0) for word, value in a.items())


def integer_vectors(words, laws, quantum):
    scale = lcm(2, *(len(mid) for _, mid, _ in words))
    a0 = {w: scale * p for w, p in laws[1].items()}
    b0 = {w: (scale // 2) * (laws[0][w] + laws[2][w]) for w in a0}
    area_unit = quantum * scale
    both = []
    for first, mid, last in words:
        a = {w: n * (area_unit // len(mid)) for w, n in Counter(mid).items()}
        b = Counter(first + last)
        for w in b:
            b[w] *= area_unit // 2
        assert sum(a.values()) == sum(b.values()) == area_unit
        both.append((a, b))
    assert sum(a0.values()) == sum(b0.values()) == area_unit
    return scale, a0, b0, both


def moments(words, laws, quantum, audit):
    d, a0, b0, vectors = integer_vectors(words, laws, quantum)
    size = len(vectors)
    n = comb(size, 2)
    aa0, ab0, bb0 = dot(a0, a0), dot(a0, b0), dot(b0, b0)
    if audit:
        by_line = [(a, b, dot(a, a0), dot(a, b0), dot(b, a0), dot(b, b0))
                   for a, b in vectors]
        aa = ab = bb = 0
        for (a, b, ai, ae, bi, be), (c, e, ci, ce, ei, ee) in combinations(by_line, 2):
            aa += dot(a, c) - ai - ci + aa0
            ab += dot(a, e) + dot(b, c) - ae - ce - bi - ei + 2 * ab0
            bb += dot(b, e) - be - ee + bb0
    else:
        total_a, total_b = Counter(), Counter()
        for a, b in vectors:
            total_a.update(a)
            total_b.update(b)
        aa = (dot(total_a, total_a) - sum(dot(a, a) for a, _ in vectors)) // 2
        aa += n * aa0 - (size - 1) * dot(total_a, a0)
        ab = dot(total_a, total_b) - sum(dot(a, b) for a, b in vectors)
        ab += 2 * n * ab0 - (size - 1) * (dot(total_a, b0) + dot(total_b, a0))
        bb = (dot(total_b, total_b) - sum(dot(b, b) for _, b in vectors)) // 2
        bb += n * bb0 - (size - 1) * dot(total_b, b0)
    return d, [aa, ab, bb]


def part(target, donors, fit, audit, budget):
    selected = line_inputs(target)
    n = comb(len(selected), 2)
    geometry = [(line, [[x.index for x in role] for role in roles])
                for line, roles in selected.items()]
    out = dict(n=n, familiar=len(target), lines=len(selected), donors=len(donors),
               geometry_sha=sha256(encode(geometry)).hexdigest())
    if not n:
        return out
    assigned = ref.local_profiles(donors, fit, (0, 1, 2), audit)
    laws = {r: paired.cap.fitpack.integer_law(law, audit) for r, law in assigned.items()}
    words = [[[r.word for r in c] for c in roles] for roles in selected.values()]
    d, terms = moments(words, laws, Q, audit)
    assert all(abs(x) <= limit * n * (Q * d)**2 for x, limit in zip(terms, (2, 4, 2), strict=True))
    budget()
    return out | dict(d=d, terms=terms, law_sha=sha256(encode(laws)).hexdigest())


def group_rates(parts):
    observed = [p for p in parts if p["n"]]
    n = sum(p["n"] for p in observed)
    if not n:
        return dict(n=0)
    terms = [sum(Fraction(1000 * p["terms"][i], n * (Q * p["d"])**2) for p in observed)
             for i in range(3)]
    rate = terms[0] - terms[1] + terms[2]
    return dict(n=n, components=list(map(str, terms)), rate=str(rate))


def describe(ledger, seed, audit):
    parts = {g: [z for p in book.values() for z in p["parts"]] for g, book in ledger.items()}
    groups = {g: group_rates(values) for g, values in parts.items()}
    rates = {g: Fraction(item["rate"]) for g, item in groups.items() if item["n"]}
    support = dict(n=sum(e["n"] for e in groups.values()), groups=len(rates),
                   familiar=sum(p["familiar"] for ps in parts.values() for p in ps),
                   eligible_lines=sum(p["lines"] for ps in parts.values() for p in ps),
                   paired_parts=sum(p["n"] > 0 for ps in parts.values() for p in ps))
    support["passes"] = support["n"] >= 250 and support["groups"] >= 20
    out = dict(ledger=ledger, groups=groups, support=support, decision="UNASSESSABLE")
    if not support["passes"]:
        return out
    effect = paired.roles.statistic({g: (x, x) for g, x in rates.items()}, seed, audit, 1)
    components = [float(sum(Fraction(groups[g]["components"][i]) for g in rates) / len(rates))
                  for i in range(3)]
    assert abs(components[0] - components[1] + components[2] - float(sum(rates.values()) / len(rates))) < 1e-10
    return out | dict(effect=effect, components=components, decision=paired.stage_status(effect))


def joint(results):
    assessed = {v: p["decision"] for v, p in results.items()}
    for decision, label in (("NEGATIVE", "STATIONARY_EXCLUDED"), ("POSITIVE", "COMMON_SHIFT_EXCLUDED")):
        excluded = [v for v, status in assessed.items() if status == decision]
        if excluded:
            return label + ("_BOTH" if len(excluded) == len(VIEWS) else "_" + excluded[0])
    if all(s == "EQUIVALENT" for s in assessed.values()):
        return "EQUIVALENT_BOTH"
    return "UNASSESSABLE" if "UNASSESSABLE" in assessed.values() else "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for index, v in enumerate(VIEWS):
        pages = defaultdict(lambda: defaultdict(list))
        for locus, row in sorted(entries[v].items()):
            pages[row["group"]][row["page"]].extend(ref.half.span(locus, row["tokens"]))
        ledger = {}
        for f in sorted({folds[g] for g in pages}):
            fit = ref.hidden.WidthFit([r for g, book in pages.items() if folds[g] != f
                                       for rows in book.values() for r in rows])
            checkpoint(dict(stage="WIDTH_FIT", view=v, fold=f, vocabulary=len(fit.familiar)))
            for g, book in sorted(pages.items()):
                if folds[g] != f:
                    continue
                ledger[g] = {}
                for p, rows in sorted(book.items()):
                    frame = ref.parity.divide(rows, audit)
                    common = [[r for r in side if r.word in fit.familiar] for side in frame] if frame else []
                    ledger[g][p] = dict(original_slots=len(rows),
                                        parts=[part(x, common[1-i], fit, audit, budget)
                                               for i, x in enumerate(common)])
                checkpoint(dict(stage="LINE_PRODUCTS", view=v, group=g, fold=f, pages=len(book)))
                budget()
        views[v] = describe(ledger, 2014000+100*index, audit)
    pages = [p for view in views.values() for g in view["ledger"].values() for p in g.values()]
    if not owned:
        assert len(pages) == 183 and sum(len(p["parts"]) for p in pages) == 252
        assert [views[v]["support"]["familiar"] for v in VIEWS] == [3732, 11104]
    return dict(outcome=joint(views), views=views, source_policy_counts=policy, quanta=Q,
                protected_access=False)


def qualify():
    quantum = 12
    neutral = {r: {"a": 6, "b": 6} for r in (0, 1, 2)}
    shift = {0: {"a": 2, "b": 10}, 1: {"a": 8, "b": 4}, 2: {"a": 3, "b": 9}}
    positive = ([["b"], ["a"], ["b"]], [["b"], ["a", "a", "a"], ["b"]])
    negative = (positive[0], [["a"], ["b", "b"], ["a"]])
    zero = ([["a"], ["a", "a"], ["a"]], positive[0])
    varying = [positive[0], negative[1], [["a"], ["a", "b", "a"], ["b"]]]
    for words, law, expected in ((positive, neutral, 2), (negative, neutral, -2), (zero, neutral, 0),
                                 (varying, shift, None)):
        explicit = [[{w: Fraction(c.count(w), len(c)) - Fraction(law[r][w], quantum) for w in ("a", "b")}
                     for r,c in enumerate(line)] for line in words]
        def fractions(line):
            f, i, e = line
            return i, {w: (f[w] + e[w])/2 for w in f}
        aa = ab = bb = 0
        for (l, m), (n, p) in combinations(map(fractions, explicit), 2):
            aa += dot(l, n)
            ab += dot(l, p) + dot(m, n)
            bb += dot(m, p)
        a = aa - ab + bb
        assert a == expected or expected is None
        for audit in (False, True):
            d, vals = moments(words, law, quantum, audit)
            assert [Fraction(x, (quantum*d)**2) for x in vals] == [aa, ab, bb]
    rows = [r for k, ws in enumerate((["a", "b", "b"], ["b", "a"], ["b", "b", "a"]), 1)
            for r in ref.half.span("f1r."+str(k), ws)]
    assert set(line_inputs(rows)) == {"f1r.1", "f1r.3"}
    assert set(line_inputs([x for x in rows if x.word == "b"])) == set()
    assert joint({"Z": {"decision": "NEGATIVE"}, "I": {"decision": "UNASSESSABLE"}}) == "STATIONARY_EXCLUDED_Z"
    for audit in (False, True):
        for n, status in ((-2, "NEGATIVE"), (-1, "OPEN"), (0, "EQUIVALENT"), (1, "OPEN"), (2, "POSITIVE")):
            data = {str(g): (Fraction(n), Fraction(n)) for g in range(25)}
            assert paired.stage_status(paired.roles.statistic(data, 1, audit, 1)) == status


def fixture():
    for row, split, folds in paired.fixture():
        if row["source"] == "IT":
            words = ["bar", "baa", "baa", "baa", "baa", "baa", "bar"]
            alphabet = "abcdefghijklmnopqrstuvwxyz"
            code = dict(zip(alphabet, "123456789abcdefghijklmnopq", strict=True))
            units = [["A"+code[c] for c in w] for w in words]
            spans = [[dict(start=i, end=i+1, code=u, rule_line=1) for i,u in enumerate(w)] for w in units]
            row = row | dict(tokens=words, units=units, spans=spans)
        yield row, split, folds

def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=HARD_SECONDS:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v['support']['passes'] for v in result['views'].values())
        assert all(v['effect'] for v in result['views'].values())
        assert not result['protected_access']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['signed exact and dense reference cases', 'varying interior counts and complete role eligibility',
                'decision margins and two full-size invented pipeline passes']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
