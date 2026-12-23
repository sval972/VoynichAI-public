"""Offline artificial controls. Python -I -B -S."""
from itertools import product, combinations_with_replacement


def relation(a, b):
    # Inclusive dates. (earliest start, latest start, earliest finish, latest finish)
    s, t, u, v = a
    x, y, z, w = b
    if s > t or u > v or x > y or z > w or s > v or x > w:
        return "conflict"
    if v < x:
        return "before"
    if w < s:
        return "after"
    if max(s,u) >= min(y,w) and max(z,x) >= min(t,v):
        return "overlap"
    return "possible"


def check():
    pairs = list(combinations_with_replacement(range(4), 2))
    spans = [s+f for s, f in product(pairs, repeat=2)]
    def schedules(r):
        return [(i,j) for i,j in pairs if r[0]<=i<=r[1] and r[2]<=j<=r[3]]
    seen = set()
    for a, b in product(spans,repeat=2):
        outcomes = {"before" if j < k else "after" if l < i else "overlap"
                    for (i,j),(k,l) in product(schedules(a), schedules(b))}
        expected = ("conflict" if not outcomes else next(iter(outcomes))
                    if len(outcomes)==1 else "possible")
        assert relation(a,b) == expected
        seen.add(expected)
    assert len(seen)==5
    # No dates: both orders and simultaneity possible for the very same payment order.
    assert relation((1,2,1,2), (1,2,1,2)) == "possible"
    # Names on a bill need only distinguish two principals.
    # Number workers canonically. Assistants can occupy further roles.
    totals = {len({0,1,p,q}) for p,q in product(range(4),repeat=2)}
    assert totals == {2,3,4}
    assert relation((2,2,1,1),(0,1,2,3))=="conflict"
    print(len(spans)**2, sorted(seen), sorted(totals))


if __name__ == "__main__":
    check()
