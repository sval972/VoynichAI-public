"""Cross-face preservation of named word partners under restricted correspondences."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb
from random import Random

import numpy as np

from src.statistics.leaf_word_evaluation import seed

PANELS = ("WIDTH", "ENDS")


def face_graph(rows, words, audit=False):
    size = len(words)
    graph = np.zeros((size, size), dtype=np.int64)
    if audit:
        appears = [{i for i, row in enumerate(rows) if word in row} for word in words]
        for i, j in combinations(range(size), 2):
            graph[i, j] = graph[j, i] = bool(appears[i] & appears[j])
    else:
        index = {word: i for i, word in enumerate(words)}
        for row in rows:
            members = [index[word] for word in set(row) if word in index]
            graph[np.ix_(members, members)] = 1
        np.fill_diagonal(graph, 0)
    return graph


def doubled_centered(graph):
    """Centered off-diagonals scaled by (n-1)(n-2), all integer."""
    n = len(graph)
    deg = graph.sum(axis=1)
    matrix = (n-1)*(n-2)*graph - (n-1)*(deg[:,None]+deg[None,:]) + deg.sum()
    np.fill_diagonal(matrix, 0)
    assert not matrix.sum(axis=1).any()
    return matrix


def count_scores(a, b, orders, audit):
    """Return raw edge overlap and (n-2)*overlap - degree dot product."""
    n = len(a)
    i, j = np.nonzero(np.triu(a, 1))
    raw = b[orders[:, i], orders[:, j]].sum(axis=1)
    if audit:
        coords = np.triu_indices(n, 1)
        selected = a[coords].astype(bool)
        exhaustive = b[orders[:,coords[0]], orders[:,coords[1]]]
        assert np.array_equal(raw, exhaustive[:,selected].sum(axis=1))
        center = doubled_centered(b)
        projected = center[orders[:,i], orders[:,j]].sum(axis=1)
        num = projected - len(i)*int(b.sum())
        assert not (num % (n-1)).any()
        adjusted = num // (n-1)
    else:
        adjusted = (n-2)*raw - b.sum(axis=1)[orders] @ a.sum(axis=1)
    return raw, adjusted


def mean_scores(a, b, cells):
    """Exact expectation under uniformly permuting the labels in each cell."""
    n = len(a)
    raw = Fraction()
    dot = Fraction()
    da, db = a.sum(axis=1), b.sum(axis=1)
    for idx, group in enumerate(cells):
        count = len(group)
        dot += Fraction(int(sum(da[group]))*int(sum(db[group])), count)
        if count > 1:
            rr = int(a[np.ix_(group,group)].sum())//2
            vv = int(b[np.ix_(group,group)].sum())//2
            raw += Fraction(rr*vv,comb(count,2))
        for other in cells[:idx]:
            rr = int(a[np.ix_(group,other)].sum())
            vv = int(b[np.ix_(group,other)].sum())
            raw += Fraction(rr*vv,count*len(other))
    return raw, (n-2)*raw-dot


def leaf(front, back, identity, audit=False, draws=999):
    fc = Counter(w for row in front for w in row)
    bc = Counter(w for row in back for w in row)
    words = sorted(fc.keys() & bc.keys())
    n = len(words)
    row = dict(types=n, pairs=comb(n,2), front_tokens=sum(fc.values()), back_tokens=sum(bc.values()))
    if n < 4:
        return row
    a = face_graph(front, words, audit)
    b = face_graph(back, words, audit)
    row["edges"] = [int(a.sum())//2,int(b.sum())//2]
    row["panels"] = {}
    for panel in PANELS:
        blocks = defaultdict(list)
        for i, w in enumerate(words):
            key = (len(w),fc[w],bc[w])
            if panel == "ENDS":
                key += (w[0],w[-1])
            blocks[key].append(i)
        cells = list(blocks.values())
        mobile = [g for g in cells if len(g)>1]
        expected = mean_scores(a,b,cells)
        rng = Random(seed("E2273/"+identity+"/"+panel))
        result = []
        for start in range(0,draws+1,16):
            orders = np.tile(np.arange(n), (min(16,draws+1-start),1))
            for k, order in enumerate(orders):
                if start+k:
                    for g in mobile:
                        order[g] = rng.sample(g,len(g))
            raw, adjusted = count_scores(a,b,orders,audit)
            result.extend(zip(raw.tolist(),adjusted.tolist()))
        row["panels"][panel] = dict(expected=[str(x) for x in expected],
                                    observed=result[0], random=result[1:], movable=sum(map(len,mobile)))
    return row


def evaluate(rows, panel):
    selected = [r for r in rows.values() if "panels" in r]
    if not selected:
        return dict(status="INSUFFICIENT_SUPPORT",assessed=0)
    series = []
    raw_rates = []
    for r in selected:
        rec = r["panels"][panel]
        exp = [float(Fraction(s)) for s in rec["expected"]]
        samples = np.array([rec["observed"],*rec["random"]])
        series.append((samples[:,1]-exp[1])*1000/((r["types"]-2)*r["pairs"]))
        raw_rates.append((samples[0,0]-exp[0])*1000/r["pairs"])
    matrix = np.array(series)
    full = matrix.mean(axis=0)
    informative = np.ptp(matrix,axis=1)>1e-12
    n = len(selected)
    omissions = ((full[0]*n-matrix[:,0])/(n-1)).tolist() if n>1 else []
    lower = (1+sum(full[1:]<=full[0]+1e-12))/len(full)
    upper = (1+sum(full[1:]>=full[0]-1e-12))/len(full)
    span = [min([full[0],*omissions]),max([full[0],*omissions])]
    pairs = sum(r["pairs"] for r,keep in zip(selected,informative) if keep)
    if sum(informative)<8 or pairs<300:
        status = "INSUFFICIENT_SUPPORT"
    elif min(span)>2 and upper<=.025:
        status = "PARTNER_EXCESS"
    elif max(span)<-2 and lower<=.025:
        status = "PARTNER_DEFICIT"
    else:
        status = "UNRESOLVED"
    return dict(status=status,assessed=n,informative=int(sum(informative)),pairs_in_informative=pairs,
                adjusted_per_1000=float(full[0]),omission_range=span,upper=float(upper),lower=float(lower),
                raw_excess_per_1000=float(np.mean(raw_rates)),
                raw_observed=sum(r["panels"][panel]["observed"][0] for r in selected),
                raw_expected=float(sum(Fraction(r["panels"][panel]["expected"][0]) for r in selected)))
