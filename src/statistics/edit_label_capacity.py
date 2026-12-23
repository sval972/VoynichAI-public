"""Maximum explained edge weight with one radius-one spelling label per type."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations


def radius_one(word, alphabet):
    labels = {word}
    for i in range(len(word)):
        labels.add(word[:i] + word[i + 1:])
        labels.update(word[:i] + c + word[i + 1:] for c in alphabet)
    for i in range(len(word) + 1):
        labels.update(word[:i] + c + word[i:] for c in alphabet)
    return labels


def near(a, b):
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) > len(b):
        a, b = b, a
    return len(b) == len(a) + 1 and any(b[:i] + b[i+1:] == a for i in range(len(b)))


def common_by_edge(a, b):
    # Independent generator. The shorter common labels must be deletions of b.
    # Longer common labels must be b or a substitution of b.
    assert len(a) + 1 == len(b)
    return {b[:i] + b[i+1:] for i in range(len(b)) if near(a, b[:i] + b[i+1:])}


def audit_labels(edges, alphabet):
    book = defaultdict(set)
    for a, b, _ in edges:
        candidates = common_by_edge(a, b) | {b}
        for i in range(len(b)):
            for c in alphabet:
                y = b[:i] + c + b[i+1:]
                if near(a, y):
                    candidates.add(y)
        for y in candidates:
            assert near(a, y) and near(b, y)
            book[a].add(y)
            book[b].add(y)
    return book


def parts(edges):
    incident = defaultdict(list)
    for i, (a, b, _) in enumerate(edges):
        incident[a].append(i)
        incident[b].append(i)
    pending = set(incident)
    for root in sorted(incident):
        if root not in pending:
            continue
        pending.remove(root)
        stack = [root]
        indexes = set()
        while stack:
            node = stack.pop()
            for i in incident[node]:
                indexes.add(i)
                a, b, _ = edges[i]
                other = b if node == a else a
                if other in pending:
                    pending.remove(other)
                    stack.append(other)
        yield tuple(edges[i] for i in sorted(indexes))


def component_optimum(edges, book, budget=120000):
    """Branch on a connected inconsistent edge set. Every assignment cuts it."""
    nodes = sorted({w for a, b, _ in edges for w in (a, b)})
    labels = sorted(set.union(*(book[w] for w in nodes)))
    ids = {s: i for i, s in enumerate(labels)}
    balls = {w: sum(1 << ids[s] for s in book[w]) for w in nodes}
    index = {row: 1 << i for i, row in enumerate(edges)}
    calls = 0

    def components(mask):
        return parts([e for i, e in enumerate(edges) if mask & (1 << i)])

    def intersection(piece):
        first, *rest = sorted({w for a,b,_ in piece for w in (a,b)})
        common = balls[first]
        for w in rest:
            common &= balls[w]
        return common

    @lru_cache(maxsize=None)
    def conflict(mask):
        for piece in components(mask):
            if not intersection(piece):
                return sum(index[e] for e in piece)
        return 0

    @lru_cache(maxsize=None)
    def solve(mask):
        nonlocal calls
        calls += 1
        if calls > budget:
            raise RuntimeError("component search budget")
        bad = conflict(mask)
        if not bad:
            return 0, mask
        core = bad
        for i in range(len(edges)):
            if core & (1 << i):
                smaller = conflict(core ^ (1 << i))
                if smaller:
                    core = smaller
        options = []
        for i, (_, _, weight) in enumerate(edges):
            if core & (1 << i):
                lost, kept = solve(mask ^ (1 << i))
                options.append((lost + weight, kept))
        return min(options)

    lost, kept = solve((1 << len(edges)) - 1)
    mapping = {w: w for w in nodes}
    for piece in components(kept):
        bits = intersection(piece)
        center = labels[(bits & -bits).bit_length() - 1]
        mapping.update((w, center) for a,b,_ in piece for w in (a,b))
    assert all(near(w, s) for w, s in mapping.items())
    assert sum(n for a,b,n in edges if mapping[a] != mapping[b]) == lost
    return lost, mapping, calls


def integer_program(edges, book):
    # Independent assignment/pair formulation used only for the second calculation.
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix
    import numpy as np
    members = defaultdict(set)
    for a,b,_ in edges:
        for label in book[a] & book[b]:
            members[label].update((a,b))
    sets = sorted({frozenset(ws) for ws in members.values()}, key=lambda ws:(-len(ws),sorted(ws)))
    maximal = []
    for ws in sets:
        if all(not ws <= other for other in maximal):
            maximal.append(ws)
    costs, row, col, val, upper = [], [], [], [], []
    def variable(weight=0):
        costs.append(-weight)
        return len(costs)-1
    def constrain(terms, limit):
        for var, coefficient in terms:
            row.append(len(upper))
            col.append(var)
            val.append(coefficient)
        upper.append(limit)
    assignment = {}
    for w in sorted({w for a,b,_ in edges for w in (a,b)}):
        options = []
        for i, ws in enumerate(maximal):
            if w in ws:
                assignment[w, i] = variable()
                options.append((assignment[w,i], 1))
        constrain(options, 1)
    for a,b,n in edges:
        for i, ws in enumerate(maximal):
            if a in ws and b in ws:
                reward = variable(n)
                constrain([(reward,1),(assignment[a,i],-1)],0)
                constrain([(reward,1),(assignment[b,i],-1)],0)
    if not costs:
        return sum(n for _,_,n in edges)
    matrix=coo_matrix((val,(row,col)),shape=(len(upper),len(costs))).tocsc()
    result=milp(np.array(costs),integrality=np.ones(len(costs)),bounds=Bounds(0,1),
                constraints=LinearConstraint(matrix,-np.inf,upper),
                options={"time_limit":15,"mip_rel_gap":0})
    if not result.success or abs(result.fun-round(result.fun))>1e-6:
        raise RuntimeError("integer-program optimum unavailable")
    return sum(n for _,_,n in edges) + round(result.fun)
