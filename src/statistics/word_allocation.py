"""Conditional assignment of intact words to two matched noninitial slots."""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import exp, fsum, log1p, log
from functools import lru_cache

import numpy as np

from src.statistics import canonical_families

MODELS = ("UNIFORM", "REPEAT", "FAMILY", "EDIT")
GRID = (0, .25, .5, 1, 2, 4)
METRICS = ("repeat", "indel", "multiple", "adjacent_indel")


@lru_cache(maxsize=100000)
def shorter_forms(word):
    return frozenset(word[:i] + word[i+1:] for i in range(len(word)))


def edge(a, b, audit):
    if len(a) > len(b):
        a, b = b, a
    if len(b) != len(a) + 1:
        return None
    if audit:
        ok = any(a == b[:i] + b[i+1:] for i in range(len(b)))
    else:
        ok = a in shorter_forms(b)
    return (a, b) if ok else None


def role(i, size):
    if i == 0:
        return "SECOND"
    return "LAST" if i == size - 1 else "INTERIOR"


def geometry(records, audit):
    """Each row holds only the original noninitial tokens, in source order."""
    cells = defaultdict(list)
    training_edges = Counter()
    for n, (page, words) in enumerate(records):
        for a, b in combinations(words, 2):
            pair = edge(a, b, audit)
            if pair:
                training_edges[pair] += 1
        for i, w in enumerate(words):
            cells[page, role(i, len(words)), len(w), w[0], w[-1]].append((n, i, w))

    @lru_cache(maxsize=100000)
    def evidence(n, i, offered):
        repeat = adjacent = 0
        matched = Counter()
        for j, context in enumerate(records[n][1]):
            if i == j:
                continue
            repeat += offered == context
            pair = edge(offered, context, audit)
            if pair:
                matched[pair] += 1
                adjacent += abs(i-j) == 1
        count = sum(matched.values())
        return (repeat, count, int(count >= 2), adjacent), matched

    differences = Counter()
    dispositions = Counter()
    for slots in cells.values():
        for (n, i, a), (m, j, b) in combinations(slots, 2):
            if n == m or a == b:
                dispositions["same_record" if n == m else "same_word"] += 1
                continue
            dispositions["offered"] += 1
            terms = [evidence(n, i, a), evidence(m, j, b), evidence(n, i, b), evidence(m, j, a)]
            totals = tuple(x + y - z - t for x, y, z, t in zip(*(v[0] for v in terms)))
            types = terms[0][1] + terms[1][1]
            types.subtract(terms[2][1])
            types.subtract(terms[3][1])
            signature = tuple(sorted((p, k) for p, k in types.items() if k))
            assert sum(k for _, k in signature) == totals[1]
            differences[totals, signature] += 1
    return differences, training_edges, dispositions


def features(table, mapping):
    book = Counter()
    for (metrics, pairs), n in table.items():
        family = sum(k for (a, b), k in pairs if mapping.get(a, a) == mapping.get(b, b))
        # Eligible comparisons use either sign of the observed-minus-swapped difference.
        book[metrics + (family,)] += n
    return book


def logprob(energy):
    return min(0., energy) - log1p(exp(-abs(energy)))


def model_vector(key):
    repeat, indel, _, _, family = key
    return ((0, 0), (repeat, 0), (repeat, family), (repeat, indel))


def fit(books):
    fitted = []
    for m in range(4):
        counts = Counter()
        for book in books:
            for key, n in book.items():
                counts[model_vector(key)[m]] += n
        grid = ((0, 0),) if m == 0 else product(GRID, (0,) if m == 1 else GRID)
        def objective(ab):
            a, b = ab
            return fsum(n * logprob(a*x+b*y) for (x,y),n in sorted(counts.items())) - (a*a+b*b)/2
        fitted.append(max(grid, key=objective))
    return fitted


def score(book, params):
    n_total = sum(book.values())
    panel = 0
    active = Counter()
    scores = np.zeros(4)
    residuals = np.zeros((4, 4))
    for key, n in sorted(book.items()):
        if not any((key[0], key[1], key[4])):
            continue
        panel += n
        energies = [a*x+b*y for (a,b),(x,y) in zip(params,model_vector(key))]
        for j, e in enumerate(energies):
            scores[j] += n * (1 + logprob(e)/log(2))
            residuals[j] += n * exp(logprob(-e)) * np.array(key[:4])
        for i,j in combinations(range(4),2):
            if abs(energies[i]-energies[j]) > 1e-10:
                active[f"{i}-{j}"] += n
    # Calibration also includes swaps whose forecast is flat but whose clustering changes.
    for key,n in book.items():
        if not any((key[0], key[1], key[4])):
            residuals += n*.5*np.array(key[:4])
    return dict(total=n_total, panel=panel, active=dict(active), score_sum=scores.tolist(),
                residual_sum=residuals.tolist())


def interval(values, seed):
    x=np.array(values)
    rng=np.random.default_rng(seed)
    boot=x[rng.integers(len(x),size=(2000,len(x)))].mean(axis=1)
    deletes=(x.sum()-x)/(len(x)-1) if len(x)>1 else x
    return dict(mean=float(x.mean()), low=float(np.quantile(boot,.025)), high=float(np.quantile(boot,.975)),
                min_delete=float(deletes.min()),max_delete=float(deletes.max()))


def evaluate(groups, folds, audit=False, checkpoint=lambda *args: None):
    tables={}
    for g, records in sorted(groups.items()):
        tables[g]=geometry(records,audit)
        checkpoint("geometry", g)
    fits, held={},{}
    for fold in sorted(set(folds[g] for g in groups)):
        train=[g for g in sorted(groups) if folds[g]!=fold]
        test=[g for g in sorted(groups) if folds[g]==fold]
        counter=sum((tables[g][1] for g in train),Counter())
        dictionary=canonical_families.case(counter,audit)
        mapping={k:v for part in dictionary["components"] for k,v in part["mapping"].items()}
        books={g:features(table[0],mapping) for g,table in tables.items()}
        params=fit([books[g] for g in train])
        fits[str(fold)]=dict(training=train,held=test,parameters=params,types=len(mapping),
                             indel_fit_count=dictionary["total"],indel_fit_loss=dictionary["upper"])
        for g in test:
            held[g]=score(books[g],params)
        checkpoint("held",fold)
    contrasts={}
    for i,j in combinations(range(4),2):
        key=f"{i}-{j}"
        active={g:r["active"].get(key,0) for g,r in held.items() if r["active"].get(key,0)}
        eligible=[r for _,r in sorted(held.items()) if r["panel"]]
        support=sum(active.values())>=200 and len(active)>=20
        # The denominator is the entire orientation-invariant informative panel, shared by all laws.
        delta=interval([(r["score_sum"][j]-r["score_sum"][i])/r["panel"] for r in eligible],2252100) if eligible else {}
        tag="SPARSE"
        if support:
            tag="OPEN"
            if delta["low"]>.01 and delta["min_delete"]>.01: tag="GAIN"
            elif delta["high"]<-.01 and delta["max_delete"]<-.01: tag="LOSS"
            elif delta["low"]>=-.01 and delta["high"]<=.01 and delta["min_delete"]>=-.01 and delta["max_delete"]<=.01: tag="PARITY"
        contrasts[key]=dict(active=sum(active.values()),groups=len(active),status=tag,delta=delta)
    adequacy={}
    for i,m in enumerate(MODELS):
        eligible=[r for _,r in sorted(held.items()) if r["total"]]
        adequacy[m]={metric:interval([r["residual_sum"][i][j]/r["total"] for r in eligible],2252199)
                     for j,metric in enumerate(METRICS)} if eligible else {}
    return dict(fits=fits,held=held,contrasts=contrasts,adequacy=adequacy,
                dispositions={g:dict(t[2]) for g,t in tables.items()})
