"""Bounds on missed advances in rotating word dictionaries from disjoint rank intervals."""
from collections import Counter
from itertools import pairwise
import numpy as np
from src.statistics.native_phase_cycles import panels, pack, independent_gcd


def projection(records):
    lines = []
    vocabulary = {}
    slots = 0
    for key, views in records:
        slots += max(0, len(views[0]) - 1)
        counts = [Counter(words) for words in views]
        retained = []
        for rank, forms in enumerate(zip(*views, strict=True)):
            if all(table[word] == 1 for table, word in zip(counts, forms)):
                retained.append((rank, vocabulary.setdefault(forms, len(vocabulary))))
        lines.append((key, retained))
    return lines, slots, sorted(vocabulary, key=vocabulary.get)


def projected_binary(lines, audit):
    """Minimize three different losses over all assignments to the same 12 words."""
    counts = Counter(w for _, line in lines for _, w in line)
    selected = sorted((w for w in counts if counts[w] >= 2), key=lambda w: (-counts[w], w))[:12]
    index = {w: i for i, w in enumerate(selected)}
    # The last word's phase can be fixed to zero by globally complementing phases.
    models = np.arange(1 << max(0, len(index)-1), dtype=np.int32)
    totals = np.zeros((3,len(models)), dtype=np.int32)
    for _, line in lines:
        projected = [(rank,index[w]) for rank,w in line if w in index]
        if len(projected) < 2:
            continue
        if audit:
            offsets = np.stack([((models >> bit) & 1) ^ (rank % 2) for rank,bit in projected])
            jumps = np.count_nonzero(np.diff(offsets, axis=0), axis=0)
        else:
            jumps = np.zeros_like(models)
            for (p,u),(q,v) in pairwise(projected):
                jumps += ((models >> u) ^ (models >> v) ^ (q-p)) & 1
        totals[0] += jumps
        totals[1] += jumps > 1
        totals[2] += np.maximum(0,jumps-1)
    return dict(words=selected, minimum=totals.min(axis=1).tolist(),
                attaining_assignment=totals.argmin(axis=1).tolist())


def group(records, audit):
    lines, slots, words = projection(records)
    edges, intervals = [], []
    for key, row in lines:
        for (p,u),(q,v) in pairwise(row):
            assert p < q and u != v
            edges.append((u,v,q-p))
            intervals.append([key,p,q])
    candidates = [pack(edges,seed) for seed in (0,23001,23002)]
    certs, divisor = max(candidates,key=lambda item:len(item[0]))
    if audit:
        assert divisor == independent_gcd(list(reversed(edges)))
        used = set()
        for cert in certs:
            assert independent_gcd([edges[i] for i in reversed(cert)]) == 1
            for i in cert:
                key,p,q = intervals[i]
                slots_used = {(tuple(key),j) for j in range(p,q)}
                assert used.isdisjoint(slots_used)
                used.update(slots_used)
    return dict(n=slots, lines=len(lines), number_intervals=len(edges), lower=len(certs),
                divisor=divisor, certificates=certs, edges=edges, intervals=intervals,
                projected=projected_binary(lines,audit), vocabulary=words)


def summarize(rows):
    bounds = {}
    for name in ('n','lines','number_intervals','lower','binary','multi','excess'):
        bounds[name] = sum(r[name] for r in rows.values())
    affected = sum(r['lower']>0 for r in rows.values())
    cap_groups = sum(r['multi']>0 for r in rows.values())
    denomin = bounds['n']
    fractions = [(bounds['lower']-r['lower'])/(denomin-r['n']) for r in rows.values() if r['n']<denomin]
    floor = min([bounds['lower']/denomin,*fractions]) if denomin else 0
    return dict(**bounds,affected=affected,cap_groups=cap_groups,minimum_omission=floor,
                distributed=denomin>=1000 and affected>=8 and floor>.01,
                distributed_cap=cap_groups>=8, groups=rows)
