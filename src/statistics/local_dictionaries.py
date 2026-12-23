"""Exact star-forest costs under paired, exposure-matched record assignments."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from statistics import median

from src.statistics import canonical_families as families
from src.statistics import dictionary_transport as transport

VIEWS = ("ZL_EVA", "IT_EVA")
COHORTS = 199


def component_solution(edges, weights, audit):
    paths = transport.independent_paths(edges) if audit else families.path_triples(edges)
    if not paths:
        return 0, 0
    if audit and len(edges) <= 7:
        cost, retained = families.exact(edges, weights, paths, True)
        removed = sum(1 << i for i in range(len(edges)) if i not in retained)
        return cost, removed
    masks = [sum(1 << i for i in path) for path in paths]
    if audit:
        masks.reverse()
    states = 0

    @lru_cache(maxsize=None)
    def solve(active):
        nonlocal states
        states += 1
        if states > 100000:
            raise RuntimeError("Exact component exceeded its registered state cap")
        conflict = next((mask for mask in masks if active & mask == mask), 0)
        if not conflict:
            return 0, 0
        choices = []
        while conflict:
            bit = conflict & -conflict
            i = bit.bit_length() - 1
            cost, omitted = solve(active ^ bit)
            choices.append((cost + weights[i], -(omitted | bit)))
            conflict ^= bit
        cost, negative_mask = min(choices)
        return cost, -negative_mask

    try:
        return solve((1 << len(edges)) - 1)
    finally:
        solve.cache_clear()


def make_solver(audit):
    @lru_cache(maxsize=8192)
    def cached(rows):
        edges = [(x, y) for x, y, _ in rows]
        weights = [n for _, _, n in rows]
        loss, omitted = component_solution(edges, weights, audit)
        retained = [i for i in range(len(edges)) if not (omitted >> i) & 1]
        mapping = families.assignment(edges, retained)
        assert loss == sum(w for (x, y), w in zip(edges, weights) if mapping[x] != mapping[y])
        return loss, omitted

    def minimum(counter, keep=False):
        edges = sorted(counter)
        loss = 0
        proof = []
        for comp in families.components(edges):
            rows = tuple((*edges[i], counter[edges[i]]) for i in comp)
            cost, mask = cached(rows)
            loss += cost
            if keep:
                local = [(x, y) for x, y, _ in rows]
                retained = [i for i in range(len(rows)) if not (mask >> i) & 1]
                proof.append(dict(edges=rows, omitted_mask=mask, loss=cost,
                                  mapping=families.assignment(local,retained)))
        return loss, proof
    return minimum


def band(count):
    return int(count > 5) + int(count > 9)


def extract(matched, old_graphs, audit):
    indexes = {v: {(r["page"],r["locus"]):r for r in matched[v]} for v in VIEWS}
    assert set(indexes[VIEWS[0]]) == set(indexes[VIEWS[1]])
    records = []
    for key in sorted(indexes[VIEWS[0]]):
        row = dict(key=key, group=indexes[VIEWS[0]][key]["group"], edges={}, words={})
        for view in VIEWS:
            r = indexes[view][key]
            assert row["group"] == r["group"]
            row["edges"][view] = families.counts([r],audit)[r["group"]]
            row["words"][view] = len(r["text"].split())
        records.append(row)
    for view in VIEWS:
        grouped = defaultdict(Counter)
        for row in records:
            grouped[row["group"]].update({(a,b):n for a,b,n in row["edges"][view]})
        rebuilt = {g:[[a,b,n] for (a,b),n in sorted(book.items())] for g,book in grouped.items()}
        assert rebuilt == old_graphs[view]
    return records


def allocation(bins, n, seed):
    order = list(range(n))
    for positions in bins.values():
        ordered = sorted(positions,key=lambda i:(sha256(f"2248/{seed}/{i}".encode("ascii")).digest(),i))
        for dest, source in zip(positions,ordered):
            order[dest] = source
    return order


def decision(actual, references, denominators):
    observed = sum(actual)
    weight = sum(denominators)
    totals = list(map(sum,references))
    effect = median(totals) - observed
    ranks = [1+sum(x <= observed for x in totals),1+sum(x >= observed for x in totals)]
    influences = []
    for i, n in enumerate(denominators):
        assert weight > n
        delta = median([s-r[i] for s,r in zip(totals,references)])-(observed-actual[i])
        influences.append(dict(difference=delta,denominator=weight-n))
    if 20*effect >= weight and ranks[0]*40 <= len(totals)+1 and all(x["difference"]>0 for x in influences):
        status = "PHYSICAL_GROUPS_MORE_CONSISTENT"
    elif -20*effect >= weight and ranks[1]*40 <= len(totals)+1 and all(x["difference"]<0 for x in influences):
        status = "PHYSICAL_CONFLICT_CONCENTRATION"
    else:
        status = "UNRESOLVED_LOCALITY"
    allows = [10*observed <= weight]+[10*(observed-a)<=weight-n for a,n in zip(actual,denominators)]
    return dict(status=status, actual_loss=observed, weight=weight, reference_median=median(totals),
                reference_range=[min(totals),max(totals)], difference=effect, ranks=ranks,
                influences=influences, group_dictionaries_allow_ninety_all=all(allows),
                group_dictionaries_exclude_ninety_all=not any(allows))


def evaluate(records, audit, checkpoint):
    assert len(records) == 679 and len({tuple(r["key"]) for r in records}) == len(records)
    groups = sorted({r["group"] for r in records})
    assert len(groups) == 43
    slots = [groups.index(r["group"]) for r in records]
    books = {v:[Counter({(x,y):n for x,y,n in r["edges"][v]}) for r in records] for v in VIEWS}
    bins = defaultdict(list)
    for i, r in enumerate(records):
        key = tuple(sum(books[v][i].values()) for v in VIEWS) + tuple(band(r["words"][v]) for v in VIEWS)
        bins[key].append(i)
    mobile = {i for ids in bins.values() if len({slots[i] for i in ids})>1 for i in ids}
    support = {}
    denominator = {}
    for v in VIEWS:
        active = [i for i in mobile if books[v][i]]
        counts = [0]*len(groups)
        for i, book in enumerate(books[v]):
            counts[slots[i]] += sum(book.values())
        denominator[v] = counts
        distinct = len(set().union(*(set(b) for b in books[v])))
        occupied = sum(n>0 for n in counts)
        mobile_groups = len({slots[i] for i in active})
        passes = sum(counts)>=100 and distinct>=50 and occupied>=20 and len(active)>=40 and mobile_groups>=12
        support[v] = dict(weight=sum(counts),edges=distinct,contributing_groups=occupied,
                          mobile_records=len(active),mobile_groups=mobile_groups,passes=passes)
    allocations = [allocation(bins,len(records),s) for s in range(1,COHORTS+1)]
    active = [i for i in range(len(records)) if any(books[v][i] for v in VIEWS)]
    digests = []
    for order in allocations:
        destinations = [0]*len(records)
        for j, src in enumerate(order):
            destinations[src] = slots[j]
        digests.append(transport.signature([destinations[i] for i in active]))
    base = dict(groups=groups,support=support,denominators=denominator,allocation_digests=digests,
                distinct_active_allocations=len(set(digests)))
    if not all(s["passes"] for s in support.values()) or len(set(digests)) < 190:
        return dict(**base,outcome="INSUFFICIENT_LOCALITY_SUPPORT")
    solver = make_solver(audit)
    histories = {v:[] for v in VIEWS}
    proofs = {}
    for j, order in enumerate([list(range(len(records))),*allocations]):
        for view in VIEWS:
            local = [Counter() for _ in groups]
            for dest, src in enumerate(order):
                local[slots[dest]].update(books[view][src])
            assert [sum(b.values()) for b in local] == denominator[view]
            solutions = [solver(book,keep=j==0) for book in local]
            histories[view].append([cost for cost,_ in solutions])
            if j==0:
                proofs[view] = [proof for _,proof in solutions]
        checkpoint(j)
    endpoints = {v:decision(histories[v][0],histories[v][1:],denominator[v]) for v in VIEWS}
    statuses = {e["status"] for e in endpoints.values()}
    outcome = next(iter(statuses)) if len(statuses)==1 else "UNRESOLVED_LOCALITY"
    return dict(**base,physical_certificates=proofs,losses=histories,endpoints=endpoints,outcome=outcome)
