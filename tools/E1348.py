"""Held-out nested whole-word equality moments at fixed lengths."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import json
from math import comb, fsum, log2, sqrt
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1342 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1348"
REG = "data/metadata/E1348_registration.json"
MODELS = ("one", "four")
METRICS = ("between_residual", "within_residual", "one_residual", "four_residual", "one_four")


def powers(counter, degree, audit):
    if audit:
        return sum(comb(n, degree) for n in counter.values())
    if degree == 2:
        return sum(n*(n-1) for n in counter.values())//2
    return sum(n*(n-1)*(n-2) for n in counter.values())//6


def prepare(frame, audit):
    result = {}
    for row in frame:
        g = row["group"]
        words = row["line"].split(" ")[1:]
        bins = defaultdict(Counter)
        for w in words:
            bins[len(w)][w] += 1
        item = result.setdefault(g, dict(fold=row["fold"], words=defaultdict(Counter),
                                       counts=defaultdict(lambda:[0]*6), lines=0))
        assert item["fold"]==row["fold"]
        item["lines"] += 1
        for n,c in bins.items():
            item["words"][n].update(c)
            k = c.total()
            q = item["counts"][n]
            q[0] += comb(k,2)
            q[1] += powers(c,2,audit)
            q[4] += comb(k,3)
            q[5] += powers(c,3,audit)
    for item in result.values():
        for n,c in item["words"].items():
            q = item["counts"][n]
            q[2] = comb(c.total(),2)-q[0]
            q[3] = powers(c,2,audit)-q[1]
            assert all(0<=q[i+1]<=q[i] for i in (0,2,4))
    return result


def moments(words, length):
    n = words.total()
    u = Fraction(1,len(base.ALPHABET)**length)
    if not n:
        return u,u*u
    p2,p3 = (Fraction(sum(c**k for c in words.values()),n**k) for k in (2,3))
    a,b = Fraction(99,100),Fraction(1,100)
    return (a*a*p2+(2*a*b+b*b)*u,
            a**3*p3+3*a*a*b*p2*u+(3*a*b*b+b**3)*u*u)


def fit(groups, fold):
    training = [g for g in groups.values() if g["fold"]!=fold]
    words, pairs = defaultdict(Counter), defaultdict(lambda:[0]*4)
    for g in training:
        for n,c in g["words"].items():
            words[n].update(c)
            for i,x in enumerate(g["counts"][n][:4]):
                pairs[n][i] += x
    ps = {n:moments(c,n) for n,c in words.items()}
    between = sum((q[3]-q[2]*ps[n][0] for n,q in pairs.items()),Fraction())
    within = sum((q[1]-q[0]*ps[n][0] for n,q in pairs.items()),Fraction())
    d_between = sum((q[2]*(1-ps[n][0]) for n,q in pairs.items()),Fraction())
    d_within = sum((q[0]*(1-ps[n][0]) for n,q in pairs.items()),Fraction())
    if not d_between or not d_within:
        return None,ps
    raw_g2 = between/d_between
    g2 = min(Fraction(1,16),max(Fraction(),raw_g2))
    raw_l2 = within/d_within-g2
    g = sqrt(float(g2))
    max_l = (1-g)/2
    l = min(max_l,sqrt(max(0.,float(raw_l2))))
    return dict(g=g,l=l,raw_g2=str(raw_g2),raw_l2=str(raw_l2),
                clipped_g=g2!=raw_g2,clipped_l=raw_l2<0 or float(raw_l2)>max_l**2,
                between=sum(q[2] for q in pairs.values()),within=sum(q[0] for q in pairs.values())),ps


def triple(p2,p3,g,l,k,audit):
    per_anchor = l/sqrt(k)
    if audit:
        probs = (g,*([per_anchor]*k),max(0.,1-g-k*per_anchor))
        fresh = len(probs)-1
        terms = []
        for inds in product(range(len(probs)),repeat=3):
            distinct = len({i for i in inds if i!=fresh})+inds.count(fresh)
            event = (1.,p2,p3)[distinct-1]
            a,b,c = (probs[i] for i in inds)
            terms.append(a*b*c*event)
        return fsum(terms)
    s2 = g*g+l*l
    s3 = g**3+k*per_anchor**3
    return s3+3*(s2-s3)*p2+(1-3*s2+2*s3)*p3


def measure(groups, models, audit, budget):
    result = {}
    for g,item in sorted(groups.items()):
        budget()
        parameters, ps = models[item["fold"]]
        a,b = parameters["g"],parameters["l"]
        counts = [0]*6
        expected = defaultdict(list)
        logs = {m:[] for m in MODELS}
        for n, q in sorted(item["counts"].items()):
            for i,x in enumerate(q):
                counts[i] += x
            p2,p3 = map(float,ps.get(n) or moments(Counter(),n))
            for role, trials, s2 in (("between",q[2],a*a),("within",q[0],a*a+b*b)):
                expected[role].append(trials*(p2+(1-p2)*s2))
            if q[4]:
                for m,k in zip(MODELS,(1,4),strict=True):
                    p = triple(p2,p3,a,b,k,audit)
                    expected[m].append(q[4]*p)
                    log_hit = q[5]*log2(p) if q[5] else 0.
                    log_miss = (q[4]-q[5])*log2(1-p) if q[4]>q[5] else 0.
                    logs[m].append(log_hit+log_miss)
        result[g] = dict(lines=item["lines"], counts=counts,
                         expected={k:fsum(v) for k,v in expected.items()},
                         log_score={k:fsum(v) for k,v in logs.items()})
    return result


def summarize(groups, seed, audit):
    mapper = base.reference_bootstrap if audit else base.bootstrap
    data = defaultdict(list)
    for g,r in sorted(groups.items()):
        w,wh,b,bh,t,th = r["counts"]
        e = r["expected"]
        for k,n,x in (("within_residual",w,wh-e["within"]),("between_residual",b,bh-e["between"]),
                      ("one_residual",t,th-e.get("one",0.)),("four_residual",t,th-e.get("four",0.)),
                      ("one_four",t,r["log_score"]["one"]-r["log_score"]["four"])):
            if n:
                data[k].append(dict(group=g,glyphs=n,gain_bits=x))
    return {k:mapper(data[k],seed) for k in METRICS}


def decide(summaries):
    if not summaries:
        return "UNASSESSABLE_TRIPLE_SUPPORT"
    def calibrated(s, k):
        return s[k]["low"]>=-.005 and s[k]["high"]<=.005
    if not all(calibrated(s,k) for s in summaries.values() for k in ("within_residual","between_residual")):
        return "PAIR_CALIBRATION_MISSED"
    if all(calibrated(s,"one_residual") and s["one_four"]["mean"]>.001 and s["one_four"]["low"]>0
           for s in summaries.values()):
        return "ONE_LINE_ANCHOR_PREFERRED"
    if all(calibrated(s,"four_residual") and s["one_four"]["mean"]<-.001 and s["one_four"]["high"]<0
           for s in summaries.values()):
        return "FOUR_LINE_ANCHORS_PREFERRED"
    if all(s[k]["mean"]>.005 and s[k]["low"]>0 for s in summaries.values()
           for k in ("one_residual","four_residual")):
        return "SHARED_TRIPLE_SHORTFALL"
    return "UNRESOLVED"


def run(audit, read, budget):
    prepared, results = {},{}
    for v in base.VIEWS:
        rows = read(v)
        groups = prepare(rows,audit)
        models = [fit(groups,f) for f in range(5)]
        prepared[v] = groups,models
        triples = sum(q[4] for g in groups.values() for q in g["counts"].values())
        triple_groups = sum(any(q[4] for q in g["counts"].values()) for g in groups.values())
        results[v] = dict(fits=[m[0] for m in models],
                          support=dict(lines=len(rows), groups=len(groups), triples=triples, triple_groups=triple_groups,
                                       passes=triples>=200 and triple_groups>=15 and all(m[0] is not None for m in models)))
    summaries = {}
    if all(x["support"]["passes"] for x in results.values()):
        for i,v in enumerate(base.VIEWS):
            g = measure(*prepared[v],audit,budget)
            checks = summarize(g,1348000+i,audit)
            results[v].update(groups=g,contrasts=checks)
            summaries[v] = {k:x["summary"] for k,x in checks.items()}
    return dict(outcome=decide(summaries),results=results,summaries=summaries)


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
            base.near(result, base.readgz(producer_path), 'nested equality moments')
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
