"""Forecast line-repeat concentration on disjoint within-group halves."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import comb, fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1342 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1349"
REG = "data/metadata/E1349_registration.json"


def half(lines, audit):
    internal, final = defaultdict(Counter), defaultdict(Counter)
    opportunities = defaultdict(lambda:[0,0])
    matches = 0
    for _, words in lines:
        tail = words[:-1]
        end = words[-1]
        final[len(end)][end] += 1
        bins = defaultdict(Counter)
        for w in tail:
            bins[len(w)][w] += 1
        for n,c in bins.items():
            internal[n].update(c)
            opportunities[n][0] += comb(c.total(),2)
            if n==len(end):
                opportunities[n][1] += c.total()
            if not audit:
                matches += sum(comb(k,2) for k in c.values())
                if n==len(end):
                    matches += c[end]
        if audit:
            matches += sum(a==b for a,b in combinations(words,2))
    total = sum(sum(x) for x in opportunities.values())
    expected = Fraction()
    for n,(a,b) in opportunities.items():
        c,d = internal[n],final[n]
        ci,cf = c.total(),d.total()
        if a:
            if audit:
                expected += a*Fraction(sum(comb(k,2) for k in c.values()),comb(ci,2))
            else:
                expected += a*Fraction(sum(k*k for k in c.values())-ci,ci*(ci-1))
        if b:
            words = set(c)&set(d) if audit else c
            expected += b*Fraction(sum(c[w]*d[w] for w in words),ci*cf)
    assert 0<=matches<=total and 0<=expected<=total
    return dict(lines=[i for i,_ in lines],pairs=total,matches=matches,expected=str(expected),
                eligible=len(lines)>=5 and total>=30)


def partition(group, rows, i, audit):
    def key(row):
        index = row[0]
        return sha256(f"{i}/{group}/{index}".encode("ascii")).digest(),index
    ordered = sorted(rows,key=key)
    halves = ([r for j,r in enumerate(ordered) if j%2==0],
              [r for j,r in enumerate(ordered) if j%2==1]) if audit else (ordered[::2],ordered[1::2])
    return [half(ls,audit) for ls in halves]


def prepare(frame, audit, budget):
    lines, folds = defaultdict(list),{}
    for r in frame:
        g = r["group"]
        assert folds.setdefault(g,r["fold"])==r["fold"]
        words = r["line"].split(" ")[1:]
        assert len(words)>=2 and all(words)
        lines[g].append((r["source_index"],words))
    out = {}
    for g,rows in sorted(lines.items()):
        budget()
        splits = [partition(g,rows,i,audit) for i in range(8)]
        ready = [i for i,parts in enumerate(splits) if all(h["eligible"] for h in parts)]
        assert all(len(a["lines"])+len(b["lines"])==len(rows) and not set(a["lines"])&set(b["lines"])
                   for a,b in splits)
        out[g] = dict(fold=folds[g],stratum=int(len(rows)>=20),lines=len(rows),
                      splits=splits,eligible_splits=ready,eligible=len(ready)>=4)
    return out


def rate(h):
    return 1000*(h["matches"]-Fraction(h["expected"]))/h["pairs"]


def fit(groups, fold, stratum):
    other = [r for r in groups.values() if r["fold"]!=fold and r["stratum"]==stratum and r["eligible"]]
    if len(other)<5:
        return len(other),None
    averages = [sum((rate(h) for i in r["eligible_splits"] for h in r["splits"][i]),Fraction()) /
                (2*len(r["eligible_splits"])) for r in other]
    return len(other),sum(averages,Fraction())/len(averages)


def assess(groups):
    fits = {(f,s):fit(groups,f,s) for f in range(5) for s in range(2)}
    admitted = {g:r for g,r in groups.items()
                if r["eligible"] and fits[r["fold"],r["stratum"]][1] is not None}
    result = dict(groups=groups,support=dict(all_groups=len(groups),
                  eligible_groups=sum(r["eligible"] for r in groups.values()),scoreable_groups=len(admitted),
                  directions=2*sum(len(r["eligible_splits"]) for r in admitted.values()),passes=len(admitted)>=15))
    return result, admitted, fits


def evaluate(result, admitted, fits, audit, index):
    rows = {}
    for g,r in admitted.items():
        n,baseline = fits[r["fold"],r["stratum"]]
        gains, nonpersistent, persistent, products = [],[],[],[]
        for i in r["eligible_splits"]:
            a,b = r["splits"][i]
            x,y = rate(a)-baseline,rate(b)-baseline
            products.append(x*y)
            for donor,target,deviation in ((a,y,x),(b,x,y)):
                weight = Fraction(donor["pairs"],donor["pairs"]+100)
                shift = weight*deviation
                improvement = 2*target*shift-shift*shift if audit else target*target-(target-shift)**2
                gains.append(improvement)
                nonpersistent.append(target*target)
                persistent.append((target-shift)**2)
        average = lambda xs: float(sum(xs,Fraction())/len(xs))
        rows[g] = dict(group=g,fitting_groups=n,baseline=float(baseline),directions=len(gains),
                       gain=average(gains),nonpersistent_mse=average(nonpersistent),persistent_mse=average(persistent),
                       cross_product=average(products))
    result["scored"] = rows
    sampler = base.reference_bootstrap if audit else base.bootstrap
    result["contrasts"] = {k:sampler([dict(group=g,glyphs=1,gain_bits=r[k])
                                     for g,r in sorted(rows.items())],1349000+index)
                           for k in ("gain","cross_product")}
    result["mse"] = {k:fsum(r[k] for r in rows.values())/len(rows)
                     for k in ("nonpersistent_mse","persistent_mse")}
    return {k:x["summary"] for k,x in result["contrasts"].items()}


def decision(summaries):
    if not summaries:
        return "UNASSESSABLE_PERSISTENCE_SUPPORT"
    gains = [s["gain"] for s in summaries.values()]
    if all(r["mean"]>25 and r["low"]>0 for r in gains):
        return "PERSISTENT_CONCENTRATION_PREFERRED"
    if all(r["mean"]< -25 and r["high"]<0 for r in gains):
        return "NONPERSISTENT_CONCENTRATION_PREFERRED"
    return "UNRESOLVED"


def run(audit, read, budget):
    prepared = {v:assess(prepare(read(v),audit,budget)) for v in base.VIEWS}
    results = {v:p[0] for v,p in prepared.items()}
    summaries = {}
    if all(r["support"]["passes"] for r in results.values()):
        summaries = {v:evaluate(*p,audit,i) for i,(v,p) in enumerate(prepared.items())}
    return dict(outcome=decision(summaries),results=results,summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    allowed = reg['sources']
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths qualified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        rows = json.loads(archive.read_once(path, allowed[path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        return rows

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'line concentration persistence')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        phase_receipt = prior.prior.receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
