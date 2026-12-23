"""Transport fitted pair associations between internal and space roles."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1343 as prior

base, archive = prior.base, prior.archive
ALPHABET, IDENTITY = prior.ALPHABET, prior.IDENTITY
OUT = "results/E1344"
REG = "data/metadata/E1344_registration.json"
ROLES = ("space", "inside")
CONTRASTS = (("own", "transfer"), ("own", "marginal"), ("transfer", "marginal"))


def prepare(frame, audit):
    lines, excluded = prior.prepare(frame, audit)
    rows, missing = [], []
    for line in lines:
        words = line["words"]
        pairs = ((words[i-1], words[i]) for i in range(1, len(words))) if audit else zip(words, words[1:])
        for i, (p, w) in enumerate(pairs, 1):
            ident = {k: line[k] for k in IDENTITY}
            ident["word_index"] = i
            if len(w) < 2:
                missing.append(ident)
                continue
            identity = line["source_index"], i
            rank = sha256(f"{identity[0]}/{identity[1]}".encode("ascii")).digest(), identity
            stratum = min(len(w), 3), i == len(words)-1
            for role, (a, b) in zip(ROLES, ((p[-1], w[0]), (w[0], w[1])), strict=True):
                rows.append((ident, rank, role, stratum, a, b))
    return rows, dict(excluded_lines=excluded, singleton_targets=missing)


def tables(rows, fold, audit):
    marginals, entries = defaultdict(Counter), defaultdict(list)
    for id_, rank, role, stratum, a, b in rows:
        if id_["fold"] == fold:
            continue
        marginals[role, stratum][b] += 1
        entries[role, stratum, a].append((rank, b))
    probabilities = {k: [Fraction(2*c[g]+1, 2*c.total()+len(ALPHABET)) for g in ALPHABET]
                     for k, c in marginals.items()}
    fit = {}
    for stratum, a in sorted({(k[1], k[2]) for k in entries}):
        cells = [entries.get((r, stratum, a), []) for r in ROLES]
        n = min(map(len, cells))
        if n < 10:
            continue
        fits = []
        for role, cell in zip(ROLES, cells, strict=True):
            picked = sorted(cell, key=lambda x: x[0])[:n]
            c = Counter(b for _, b in picked)
            marginal = probabilities[role, stratum]
            if audit:
                uplift = [(c[g]/m+20)/(n+20) for g, m in zip(ALPHABET, marginal, strict=True)]
            else:
                uplift = [(c[g]+20*m)/((n+20)*m) for g, m in zip(ALPHABET, marginal, strict=True)]
            assert sum(x*m for x, m in zip(uplift, marginal, strict=True)) == 1
            fits.append(uplift)
        for i, role in enumerate(ROLES):
            marginal = probabilities[role, stratum]
            raw = [m*u for m, u in zip(marginal, fits[1-i], strict=True)]
            vectors = dict(marginal=marginal, own=[m*u for m, u in zip(marginal, fits[i], strict=True)],
                           transfer=[p/sum(raw) for p in raw])
            assert all(sum(p)==1 and min(p)>0 for p in vectors.values())
            fit[role, stratum, a] = n, vectors
    return fit


def assess(frame, audit, budget):
    rows, result = prepare(frame, audit)
    models = [tables(rows, f, audit) for f in range(5)]
    ledger, scoring = [], []
    for ident, _, role, stratum, a, b in rows:
        budget()
        hit = models[ident["fold"]].get((role, stratum, a))
        n = hit[0] if hit is not None else 0
        item = dict(ident, role=role, stratum=list(stratum), context=a, target=b, training_each=n)
        ledger.append(item)
        if hit is not None:
            scoring.append((item, hit[1]))
    counts = {}
    for role in ROLES:
        supported = [x for x, _ in scoring if x["role"] == role]
        groups = len({x["group"] for x in supported})
        counts[role] = dict(targets=sum(x["role"]==role for x in ledger), supported=len(supported),
                            groups=groups, passes=len(supported)>=200 and groups>=20)
    result.update(ledger=ledger, support=counts)
    return result, scoring


def evaluate(result, scoring, audit, seed, budget):
    groups = {r: defaultdict(list) for r in ROLES}
    scored = []
    for item, vectors in scoring:
        budget()
        index = ALPHABET.index(item["target"])
        p = {k: v[index] for k, v in vectors.items()}
        gains = {a+"_"+b: log2(float(p[a]/p[b])) for a, b in CONTRASTS}
        groups[item["role"]][item["group"]].append(gains)
        scored.append(dict(source_index=item["source_index"], word_index=item["word_index"],
                           role=item["role"], probabilities={k:str(v) for k,v in p.items()}, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    result.update(scored=scored, contrasts={})
    for i, (role, group) in enumerate(groups.items()):
        result["contrasts"][role] = {}
        for a, b in CONTRASTS:
            key = a+"_"+b
            data = [dict(group=g, glyphs=len(items), gain_bits=fsum(x[key] for x in items))
                    for g, items in sorted(group.items())]
            result["contrasts"][role][key] = sampler(data, seed+i)
    return {r: {k: x["summary"] for k, x in c.items()} for r,c in result["contrasts"].items()}


def decision(summaries):
    if not summaries:
        return "UNASSESSABLE_TRANSITION_OVERLAP"
    cells = [r for v in summaries.values() for r in v.values()]
    if all(c[k]["mean"]>.02 and c[k]["low"]>0 for c in cells for k in ("own_transfer", "own_marginal")):
        return "ROLE_SPECIFIC_ASSOCIATIONS_PREFERRED"
    if all(c["transfer_marginal"]["mean"]>.02 and c["transfer_marginal"]["low"]>0
           and c["own_transfer"]["low"]>=-.02 and c["own_transfer"]["high"]<=.02 for c in cells):
        return "TRANSFERABLE_ASSOCIATIONS_WITHIN_MARGIN"
    return "UNRESOLVED"


def run(audit, read, budget):
    prepared = {v: assess(read(v), audit, budget) for v in base.VIEWS}
    results = {v: pack[0] for v, pack in prepared.items()}
    summaries = {}
    if all(s["passes"] for r in results.values() for s in r["support"].values()):
        for i, (v, pack) in enumerate(prepared.items()):
            summaries[v] = evaluate(*pack, audit, 1344000+10*i, budget)
    return dict(outcome=decision(summaries), results=results, summaries=summaries)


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
            base.near(result, base.readgz(producer_path), 'transition transfer')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        phase_receipt = prior.prior.prior.receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
