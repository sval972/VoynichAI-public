"""Independent capacities by block scheduling. Verify primal/dual or Hall directly."""
from collections import Counter
from bisect import bisect_left


def blocks(at, k):
    present = set(at)
    n = len(at)
    dp = [(0, 0)]*(n+1)
    for i in range(n-1, -1, -1):
        t = at[i]
        c = 1 + dp[bisect_left(at, t+k)][0]
        d = dp[i+1][1]
        copies = 1
        while t + copies*k in present:
            copies += 1
            d = max(d, copies-1 + dp[bisect_left(at, t+copies*k)][1])
        dp[i] = max(dp[i+1][0], c), d
    return dp[0]


def recount(words):
    unique = Counter(words)
    raw, bins = 0, Counter()
    for length in range(max(map(len, unique)), 0, -1):
        f, d = Counter(), Counter()
        for w, z in unique.items():
            seen = set()
            for i in range(len(w)-length, -1, -1):
                a = w[i:i+length]
                raw += z * w.startswith(a, i+length)
                if a in seen:
                    continue
                seen.add(a)
                j = w.find(a)
                if i == j:
                    f[a] += z
                else:
                    starts = []
                    while j >= 0:
                        starts.append(j)
                        j = w.find(a, j+1)
                    copies, adjacent = blocks(starts, length)
                    f[a] += z*copies
                    d[a] += z*adjacent
        for a in f:
            bins[length, f[a], d[a]] += 1
    return sum(map(len, words)), bins, raw


def check(bins, rows, proof, size):
    rows = [p for p in rows if p != (0, 0)]
    n = len(rows)
    if 'hall' in proof:
        selected = set(proof['hall'])
        assert selected and selected <= set(range(n))
        hits = sum(z for (_, f, d), z in bins.items()
                   if any(rows[i][0] <= f and rows[i][1] <= d for i in selected))
        assert proof['neighbors'] == hits < len(selected)
        return ['shortage', len(selected), hits]
    a, u, v = (proof[k] for k in ('assignment', 'potentials', 'prices'))
    assert len(a) == len(set(a)) == len(u) == n
    assert all(type(x) is int for x in u+v+a) and all(x <= 0 for x in v)
    # Verify each column type with its original multiplicity. Additional copies get price zero.
    j = 0
    picked = {pos: rows[i] for i, pos in enumerate(a)}
    cost = used = 0
    for cell in sorted(bins):
        k, f, d = cell
        if not any(x <= f for x, _ in rows):
            continue
        num = min(n+1, bins[cell])
        price = max(v[j:j+num])
        if num < bins[cell]:
            price = 0
        for i, (x, y) in enumerate(rows):
            if x <= f and y <= d:
                assert u[i]+price <= (k-1)*x
        for pos in range(j, j+num):
            if pos in picked:
                x, y = picked[pos]
                assert x <= f and y <= d
                cost += (k-1)*x
                used += 1
        j += num
    assert j == len(v) and used == n and cost == proof['cost'] == sum(u)+sum(v)
    return ['open' if cost+sum(x for x, _ in rows) <= size else 'length', cost]


def verify(data, rows, result):
    size, bins, raw = data
    summary, first, last = result
    assert summary == dict(frequency=check(bins, [(f, 0) for f, _ in rows], first, size),
                           squares=sum(d for _, d in rows) <= raw,
                           combined=check(bins, rows, last, size))
