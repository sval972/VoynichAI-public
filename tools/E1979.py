"""Compare same-page noninitial line dispersion with role-stock exchangeability."""

from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations, product
from math import lcm
import gzip
import json
from pathlib import Path
from random import Random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1938 as inference
from tools import E1976 as prior

base, page, encode, markers = prior.base, prior.page, prior.encode, prior.markers
SOURCE, VIEWS = prior.SOURCE, prior.VIEWS
OUT = "results/E1979"
REG = "data/metadata/E1979_registration.json"
PROTOCOL = "experiments/E1979_NONINITIAL_LINE_DISPERSION_PROTOCOL.md"
CODE = "tools/E1979.py"
DRAWS = 1999


def role_expectation(stock, n, k, audit):
    size = len(stock)
    assert size == n * k
    if not k or n < 2:
        return F(0)
    s, q = sum(stock), sum(x*x for x in stock)
    if audit:
        mean = F(s, size)
        second = k*F(q, size) + k*(k-1)*F(s*s-q, size*(size-1))
        return n*(second - (k*mean)**2)
    variance = F(q, size) - F(s, size)**2
    return F(n*k*(size-k), size-1)*variance


class Stratum:
    def __init__(self, rows, audit):
        self.n = n = len(rows)
        self.k = k = len(rows[0])-1
        assert n and k >= 0 and all(len(row) == k+1 for row in rows)
        self.interior = [x for row in rows for x in row[:-1]]
        self.final = [row[-1] for row in rows]
        totals = [sum(r) for r in rows]
        self.raw_squares = sum(x*x for x in totals)
        if audit:
            self.observed = F(sum((x-y)**2 for x, y in combinations(totals, 2)), n)
        else:
            self.observed = self.raw_squares-F(sum(totals)**2, n)
        self.expected = role_expectation(self.interior, n, k, audit) + role_expectation(self.final, n, 1, audit)
        self.disposition = "SINGLETON" if n == 1 else "CONSTANT" if not self.expected else "MOBILE"

    def permuted_squares(self, rng, audit):
        stocks = [self.interior.copy(), self.final.copy()]
        for stock in stocks:
            if audit:
                for i in range(len(stock)-1, 0, -1):
                    j = rng.randrange(i+1)
                    stock[i], stock[j] = stock[j], stock[i]
            else:
                rng.shuffle(stock)
        interior, final = stocks
        k = self.k
        return sum((x+sum(interior[i*k:(i+1)*k]))**2 for i, x in enumerate(final))

    def row(self):
        return dict(n=self.n, k=self.k+2, observed=str(self.observed), expected=str(self.expected),
                    raw_squares=self.raw_squares, disposition=self.disposition)


def rank(grouped, values, seed, audit, budget, checkpoint, view, draws=DRAWS):
    eligible = [s for s in sorted(grouped) if values[s][1] > 0]
    inverses = {g: 1/values[g][1] for g in eligible}
    scale = lcm(*(x.denominator for x in inverses.values()))
    weights = {g: int(scale*value) for g, value in inverses.items()}
    active = [(weights[g], t) for g in eligible for _, t in sorted(grouped[g].items()) if t.expected]
    rng = Random(seed)
    lower = upper = ties = 0
    digest = sha256()
    minimum = maximum = 0
    for i in range(draws):
        stat = sum(w*(s.permuted_squares(rng, audit)-s.raw_squares) for w, s in active)
        lower += stat <= 0
        upper += stat >= 0
        ties += stat == 0
        digest.update(f"{stat}\n".encode())
        minimum, maximum = min(minimum, stat), max(maximum, stat)
        if (i+1) % 100 == 0 or i+1 == draws:
            budget()
            checkpoint(dict(view=view, stage="NULL_RANK", draws=i+1, lower=lower, upper=upper))
    p = min(F(1), F(2*(1+min(lower, upper)), draws+1))
    return dict(draws=draws, lower=lower, upper=upper, ties=ties, rank=str(p), p=float(p),
                relative_draw_bounds=[str(F(z, scale*len(eligible))) for z in (minimum, maximum)],
                centered_integer_sequence_sha256=digest.hexdigest(), weighting_scale=str(scale))


def view_groups(entries, audit):
    group_rows = defaultdict(lambda: defaultdict(list))
    slot_count = 0
    for locus, row in sorted(entries.items()):
        words = row["tokens"]
        if audit:
            widths = tuple(x.cell[0] for x in list(prior.half.span(locus, words))[1:])
        else:
            widths = tuple(len(word) for word in words[1:])
        assert widths and all(widths)
        group_rows[row["group"]][(row["page"], len(words))].append(widths)
        slot_count += len(widths)
    grouped = {g: {key: Stratum(rows, audit) for key, rows in sorted(data.items())}
               for g, data in sorted(group_rows.items())}
    return grouped, [len(entries), slot_count]


def view_result(grouped, shape, seed, audit, budget, checkpoint, view, draws=DRAWS):
    values, ledger = {}, {}
    positive_lines = 0
    for group, strata in grouped.items():
        budget()
        observed = sum((s.observed for s in strata.values()), F(0))
        expected = sum((s.expected for s in strata.values()), F(0))
        lines = sum(s.n for s in strata.values() if s.expected > 0)
        assert expected > 0 or observed == 0
        positive_lines += lines
        values[group] = observed, expected
        ledger[group] = dict(observed=str(observed), expected=str(expected), mobile_lines=lines,
            strata={f"{p}/{word_count}": s.row() for (p, word_count), s in strata.items()})
        checkpoint(dict(view=view, stage="STRATA", group=group, strata=len(strata), mobile_lines=lines))
    effects = {g: float((o-e)/e) for g, (o, e) in values.items() if e > 0}
    passes = positive_lines >= 100 and len(effects) >= 25
    summary = dict(source_shape=shape, ledger=ledger, group_relative_effects=effects,
                   support=dict(lines=positive_lines, groups=len(effects), passes=passes))
    if passes:
        summary["effect"] = inference.interval(effects, seed, audit, .10)
        summary["null"] = rank(grouped, values, seed+190, audit, budget, checkpoint, view, draws)
    return summary


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for i, view in enumerate(VIEWS):
        grouped, shape = view_groups(entries[view], audit)
        if not owned:
            assert tuple(shape) == tuple(prior.projection.EXPECTED["TRAIN"][view])
        views[view] = view_result(grouped, shape, 1979000+100*i, audit, budget, checkpoint, view)
    choice = "UNASSESSABLE"
    if all(x["support"]["passes"] for x in views.values()):
        choice = "OPEN"
        for key, name in (("negative", "LOWER_DISPERSION"), ("positive", "HIGHER_DISPERSION")):
            if all(x["effect"][key] and F(x["null"]["rank"]) <= F(1, 20) for x in views.values()):
                choice = name
    return dict(views=views, outcome=choice, source_policy_counts=policy, protected_access=False)


def qualify():
    rows = [(1, 5, 2), (4, 1, 3), (2, 3, 4)]
    prod, audit = [Stratum(rows, mode) for mode in (False, True)]
    exact = 0
    for interior, final in product(permutations(prod.interior), permutations(prod.final)):
        totals = [final[i]+sum(interior[2*i:2*i+2]) for i in range(prod.n)]
        exact += F(sum((x-y)**2 for x, y in combinations(totals, 2)), prod.n)
    exact /= 4320
    assert prod.row() == audit.row() and prod.expected == exact
    assert Stratum([(1, 3)], True).disposition == "SINGLETON"
    assert Stratum([(1, 3), (1, 3)], False).disposition == "CONSTANT"
    shared = [(1, 1)]*3+[(9, 9)]*3
    compensated = [(1, 9)]*3+[(9, 1)]*3
    for expected, motif in (("positive", shared), ("negative", compensated)):
        summaries = []
        for mode in (False, True):
            grouped = {f"{g:02}": {("owned", 3): Stratum(motif, mode)} for g in range(26)}
            result = view_result(grouped, [156, 312], 1, mode, lambda: None, lambda _: None, "owned", 199)
            assert result["effect"][expected] and F(result["null"]["rank"]) <= F(1, 20)
            summaries.append(result)
        assert summaries[0] == summaries[1]


def fixture():
    code = {g: "123456789abcdefghijklmnopq"[i] for i, g in enumerate(prior.parity.ALPHABET)}
    for row, split, folds in prior.fixture():
        line = int(row["locus_id"].rsplit(".", 1)[1])
        size = 1+8*(line % 2)
        words = ["a"] + ["e"*size]*(len(row["tokens"])-1)
        units = [["A"+code[c] for c in w] for w in words]
        spans = [[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(v)] for v in units]
        yield row | dict(tokens=words, units=units, spans=spans), split, folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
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
    base.write(out+'/started.json', dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path, 'xb') as stream:
            for row, split, folds in fixture():
                stream.write(encode(row))
        for audit in (False, True):
            receipt = run_once(path, base.sha(path), split, folds, out, audit, '0'*40, True)
        assert receipt['status'] == 'AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result["outcome"] == "HIGHER_DISPERSION"
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['exhaustive two-stock moment', 'inert dispositions', 'both signed inventions',
                'exact null rank and centered integer archive', 'both complete invented phases']))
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
        print('PREFLIGHT_PASS', json.dumps(dict(phase_started=False)))
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
