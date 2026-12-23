"""Constructive free closure. Pure functions on strings or tuples, no input adapter."""
from collections import defaultdict, deque


def parse(tape, book):
    # Return one parse, or None. Nonempty words only in book.
    back = {0: None}
    for i in range(len(tape)):
        if i in back:
            for j in range(i + 1, len(tape) + 1):
                if tape[i:j] in book:
                    back.setdefault(j, i)
    if len(tape) not in back:
        return None
    out = []
    k = len(tape)
    while k:
        i = back[k]
        out.append(tape[i:k])
        k = i
    return tuple(reversed(out))


def irreducible(generators):
    result = set()
    for w in sorted(generators, key=lambda s: (len(s), s)):
        if parse(w, result) is None:
            result.add(w)
    return result


def collision(book):
    # Longer and shorter concatenations share an initial tape. Only the residual
    # string matters for reachability. Word histories keep their first units distinct.
    extensions = defaultdict(list)
    seen, work = set(), deque()

    def visit(tail, longer, shorter):
        if tail not in seen:
            seen.add(tail)
            work.append((tail, longer, shorter))
    for w in sorted(book):
        for i in range(1, len(w)):
            extensions[w[:i]].append(w)
            if w[:i] in book:
                visit(w[i:], (w,), (w[:i],))
    while work:
        r, a, b = work.popleft()
        if r in book:
            return a, b + (r,)
        for i in range(1, len(r)):
            if r[:i] in book:
                visit(r[i:], a, b + (r[:i],))
        for w in extensions[r]:
            visit(w[len(r):], b + (w,), a)
    return None


def cuts(path):
    k = 0
    points = {0}
    for w in path:
        k += len(w)
        points.add(k)
    return points


def certificate(sample):
    if not sample or type(sample[0]) not in (str, tuple) or any(type(w) != type(sample[0]) or not w for w in sample):
        raise ValueError("expected a nonempty list of nonempty strings")
    book = irreducible(set(sample))
    trace = []
    while True:
        bad = collision(book)
        if bad is None:
            break
        a, b = bad
        join = (lambda items: tuple(x for w in items for x in w)) if type(a[0]) is tuple else ''.join
        tape = join(a)
        assert tape == join(b) and a != b
        marks = sorted(cuts(a) | cuts(b))
        pieces = {tape[i:j] for i, j in zip(marks, marks[1:])}
        assert any(parse(p, book) is None for p in pieces)
        trace.append(bad)
        book = irreducible(book | pieces)
    return {'trace': trace, 'basis': sorted(book),
            'paths': [parse(w, book) for w in sample]}
