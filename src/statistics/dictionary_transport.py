"""Finite path-packing lower bounds and frozen-dictionary coverage on matched records."""
from collections import Counter, defaultdict
from hashlib import sha256
import json

from src.statistics import canonical_families as families


def signature(value):
    encoded = json.dumps(value, separators=(",", ":"), sort_keys=True).encode()
    return sha256(encoded).hexdigest()


def match(views, records, audit):
    left, right = views
    by_key = {}
    for view in views:
        rows = records[view]
        by_key[view] = {(row["page"], row["locus"]): row for row in rows}
        assert len(by_key[view]) == len(rows)
    if audit:
        shared = sorted(key for key in by_key[right] if key in by_key[left])
    else:
        shared = sorted(by_key[left].keys() & by_key[right].keys())
    assert all(by_key[left][k]["group"] == by_key[right][k]["group"] for k in shared)
    matched = {view: [by_key[view][key] for key in shared] for view in views}
    return matched, signature(shared)


def independent_paths(edges):
    neighbors = defaultdict(dict)
    for i, (x, y) in enumerate(edges):
        neighbors[x][y] = neighbors[y][x] = i
    triples = set()
    for a in neighbors:
        for b, ab in neighbors[a].items():
            for c, bc in neighbors[b].items():
                if c == a:
                    continue
                for d, cd in neighbors[c].items():
                    if d != a and d != b:
                        triples.add(tuple(sorted((ab, bc, cd))))
    return sorted(triples)


def path_charge(paths, weights, edges):
    residual = weights.copy()
    charges = []
    for path in paths:
        charge = min(residual[i] for i in path)
        if charge:
            for i in path:
                residual[i] -= charge
            charges.append([*path, charge])
    used = Counter()
    for i, j, k, n in charges:
        nodes = Counter(v for e in (edges[i], edges[j], edges[k]) for v in e)
        assert sorted(nodes.values()) == [1, 1, 2, 2] and n > 0
        for edge in (i, j, k):
            used[edge] += n
    assert all(0 <= n <= weights[i] for i, n in used.items())
    return sum(row[-1] for row in charges), signature(charges)


def measure(counts, mapping, audit):
    edges = sorted(counts)
    weights = [counts[e] for e in edges]
    paths = independent_paths(edges) if audit else families.path_triples(edges)
    forward = path_charge(paths, weights, edges)
    backward = path_charge(reversed(paths), weights, edges)
    covered = sum(counts[x, y] for x, y in edges if mapping.get(x, x) == mapping.get(y, y))
    known = sum(counts[x, y] for x, y in edges if x in mapping and y in mapping)
    total = sum(weights)
    lower = max(forward[0], backward[0])
    assert lower <= total - covered
    return dict(total=total, distinct_edges=len(edges), paths=len(paths), lower=lower,
                forward=forward, backward=backward, covered=covered, both_listed=known,
                weighted_edges_sha256=signature([[x, y, counts[x, y]] for x, y in edges]))


def classify(cases):
    assert cases and all(c["total"] > 0 for c in cases)
    if all(10 * c["lower"] > c["total"] for c in cases):
        return "TRANSPORTED_NINETY_PERCENT_EXCLUSION"
    if all(10 * c["covered"] >= 9 * c["total"] for c in cases):
        return "FROZEN_DICTIONARY_CONSTRUCTIBLE"
    return "UNRESOLVED_DICTIONARY_TRANSPORT"


def assess(views, records, groups, mappings, audit=False, checkpoint=lambda v, g: None):
    matched, roster_digest = match(views, records, audit)
    graphs = {}
    support = {}
    for view in views:
        by_group = families.counts(matched[view], audit)
        graphs[view] = {g: Counter({(x, y): n for x, y, n in by_group.get(g, [])})
                        for g in groups}
        assert set(by_group) <= set(groups)
        pooled = sum(graphs[view].values(), Counter())
        n = len(matched[view])
        occupied = sum(bool(v) for v in graphs[view].values())
        k = len(by_group)
        support[view] = dict(shared_records=n, unmatched=len(records[view])-n,
                             shared_groups=k, total_pairs=sum(pooled.values()),
                             distinct_edges=len(pooled), contributing_groups=occupied)
        support[view]["passes"] = (n >= 100 and k >= 10 and sum(pooled.values()) >= 100
                                   and len(pooled) >= 50 and occupied >= 10)
    result = dict(shared_location_sha256=roster_digest, support=support, cases={})
    if not all(row["passes"] for row in support.values()):
        return dict(**result, outcome="UNASSESSABLE_DICTIONARY_TRANSPORT")
    for view in views:
        full = sum(graphs[view].values(), Counter())
        cases = {}
        for omitted in ["FULL", *groups]:
            counter = full if omitted == "FULL" else full - graphs[view][omitted]
            cases[omitted] = measure(counter, mappings[view], audit)
            checkpoint(view, omitted)
        result["cases"][view] = cases
    return dict(**result, outcome=classify([c for items in result["cases"].values()
                                           for c in items.values()]))
