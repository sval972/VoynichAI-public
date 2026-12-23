"""Verifier independent of producer, including a paired prefix automaton UD test."""
from collections import defaultdict


def require(ok):
    if not ok:
        raise ValueError("bad free-hull certificate")


def automaton(book):
    # Tuple (uncommitted proper prefix, next character) -> successors.
    edge = defaultdict(lambda: defaultdict(set))
    for w in book:
        require(type(w) in (str, tuple) and w)
        for i, x in enumerate(w):
            edge[w[:i] if i else ''][x].add(w[:i+1] if i+1 < len(w) else '')
    return edge


def uniquely_decodable(book):
    trans = automaton(book)
    todo = [('', '', False)]
    seen = set(todo)
    while todo:
        p, q, different = todo.pop()
        for x in trans[p].keys() & trans[q].keys():
            for a in trans[p][x]:
                for b in trans[q][x]:
                    flag = different or a != b
                    if flag and not a and not b:
                        return False
                    state = (a, b, flag)
                    if state not in seen:
                        seen.add(state)
                        todo.append(state)
    return True


def accepts(trans, tape):
    states = {''}
    for c in tape:
        states = {p for q in states for p in trans[q].get(c, ())}
    return '' in states


def refine(left, right):
    # Match symbols in place. Flush a piece whenever either word runs out.
    i = j = k = h = 0
    out = []
    while i < len(left) and j < len(right):
        a, b = left[i], right[j]
        size = min(len(a)-k, len(b)-h)
        require(size > 0 and a[k:k+size] == b[h:h+size])
        out.append(a[k:k+size])
        k, h = k+size, h+size
        if k == len(a):
            i, k = i+1, 0
        if h == len(b):
            j, h = j+1, 0
    require(i == len(left) and j == len(right) and k == h == 0)
    return out


def verify(sample, proof):
    require(sample and type(sample[0]) in (str,tuple) and all(type(w)==type(sample[0]) and w for w in sample))
    require(set(proof) == {'trace', 'basis', 'paths'})
    # Support is a sufficient set of original types, not necessarily a minimum.
    forced = {w: frozenset([w]) for w in sample}
    for left, right in proof['trace']:
        require(left and right and tuple(left) != tuple(right))
        atoms = set(left) | set(right)
        require(atoms <= forced.keys())
        parents = frozenset().union(*(forced[s] for s in atoms))
        pieces = refine(left, right)
        require(any(p not in forced for p in pieces))
        for p in pieces:
            forced.setdefault(p, parents)
    basis = set(proof['basis'])
    require(len(proof['basis']) == len(basis) and basis <= forced.keys())
    require(uniquely_decodable(basis))
    used = set()
    for word, path in zip(sample, proof['paths'], strict=True):
        require(path and set(path) <= basis)
        require([x for part in path for x in part] == list(word))
        used.update(path)
    require(used == basis)
    return {t: forced[t] for t in basis}


def survives(supports, kept):
    """Sufficient only, for a nonempty retained list. No inference on False."""
    if not kept:
        return False
    present = set(kept)
    letters = {w[i:i+1] for w in present for i in range(len(w))}
    return all(x in supports and supports[x] <= present for x in letters)
