"""Invented-only finite checks. No corpus reader or dependency on the review code."""
from collections import Counter
from itertools import product


def savings(words, require_use):
    """Positive possible gains keyed by added nonliteral. Empty means none usable."""
    totals = Counter(x for w in words for x in w)
    end, count = {}, Counter()
    for line, word in enumerate(words):
        for stop in range(2, len(word) + 1):
            for start in range(stop - 1):
                t = word[start:stop]
                if start >= end.get((line, t), 0):
                    end[line, t] = stop
                    count[t] += 1
    gains = {}
    for t, q in count.items():
        if require_use:
            q = min(q, min((totals[x] - 1) // d for x, d in Counter(t).items()))
        if q:
            gains[t] = q * (len(t) - 1)
    return gains


def best(gains):
    score = max(gains.values(), default=0)
    return score, sorted(t for t in gains if gains[t] == score)


def cuts(w):
    for middle in product([False, True], repeat=len(w)-1):
        a = 0
        parts = []
        for b, cut in enumerate((*middle, True), 1):
            if cut:
                parts.append(w[a:b])
                a = b
        yield tuple(parts)


def direct(words):
    """Independent enumeration of every word's cuts. Also find free replacement optima."""
    signs = set(''.join(words))
    available, used = {}, {}
    optimum = [-1, -1]
    compounds_at_n = False
    paths = 0
    for parts in product(*(cuts(w) for w in words)):
        paths += 1
        book = {t for row in parts for t in row}
        saved = sum(map(len, words)) - sum(map(len, parts))
        for extra in (0, 1):
            if len(book) <= len(signs) + extra:
                optimum[extra] = max(optimum[extra], saved)
        longer = book - signs
        if longer and len(book) <= len(signs):
            compounds_at_n = True
        if len(longer) == 1:
            t, = longer
            available[t] = max(available.get(t, 0), saved)
            if signs <= book:
                used[t] = max(used.get(t, 0), saved)
    return available, used, optimum, compounds_at_n, paths


def verify():
    assert __debug__
    def binary(length):
        return [''.join(w) for n in range(1, length+1)
                for w in product('ab', repeat=n)]
    cases = [(w,) for w in binary(5)]
    cases += list(product(binary(4), repeat=2))
    cases += list(product(binary(2), repeat=3))
    forces = ('aa', 'aaa', 'bb', 'bbb')
    cases += [forces, ('a', 'aa', 'bb', 'b'), ('abcabca', 'abca'),
              ('a' * 7,), ('ababa', 'babab'), ('ab', 'ca', 'a')]
    paths = differences = ties = 0
    for words in cases:
        a, u, opt, compound, n = direct(words)
        assert a == savings(words, False)
        assert u == savings(words, True)
        assert opt[1] >= best(a)[0] >= best(u)[0]
        assert compound == (opt[0] > 0)
        paths += n
        differences += best(a)[0] > best(u)[0]
        ties += len(best(a)[1]) > 1
    assert best(savings(('ab', 'ab'), False)) == (2, ['ab'])
    assert savings(('a', 'b'), False) == {}
    assert savings(('aaaaa',), False)['aa'] == 2
    assert best(savings(('abab',), True)) == (1, ['ab', 'ba'])
    assert best(savings(('abab',), False)) == (3, ['abab'])
    assert best(savings(forces, True)) == (2, ['aa', 'aaa', 'bb', 'bbb'])
    assert direct(forces)[2:4] == ([0, 3], False)
    print(dict(lists=len(cases), full_segmentations=paths,
               use_reduces_best=differences, positive_optimum_ties=ties))


if __name__ == '__main__':
    verify()
