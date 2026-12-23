"""Strictly invented. Standalone isolated fixtures and optional bounded scale check."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import free_hull_limits as limits
import square_capacity as s
import square_capacity_audit as v
from itertools import product, permutations, combinations
from collections import Counter
import random


def naive(at, k):
    copies = pairs = 0
    for n in range(1, len(at)+1):
        for t in combinations(at, n):
            gaps = [b-a for a, b in zip(t, t[1:])]
            if all(x >= k for x in gaps):
                copies = n
                pairs = max(pairs, gaps.count(k))
    return copies, pairs, sum(i+k in at for i in at)


def profiles(words):
    return [(sum(w.count(i) for w in words),
             sum(a == b == i for w in words for a, b in zip(w, w[1:]))) for i in (0, 1)]


def trial(words, rows):
    a = s.census(words)
    b = v.recount(words)
    assert a == b
    result = s.assess(a, rows)
    v.verify(b, rows, result)
    return result[0]


def fixtures():
    count = 0
    for k in range(1, 6):
        for bits in range(1, 512):
            at = [i for i in range(9) if bits >> i & 1]
            q = naive(at, k)
            assert s.placements(at, k) == q and v.blocks(at, k) == q[:2]
            count += 1
    assert s.placements(list(range(5)), 1) == (5, 4, 4)
    assert s.census([b'aaaa'])[2] == 4  # including the nonprimitive root aa
    assert s.census([b'a', b'a'])[2] == 0
    assert s.bound(s.census([b'aaa']*2)[1], 6, 4) == 1
    assert s.bound(s.census([b'aaa'])[1], 6, 4) == 0
    alphabet = [bytes(w) for n in (1, 2, 3) for w in product(range(2), repeat=n)]
    examples = 0
    for images in permutations(alphabet, 2):
        for x in alphabet:
            for words in ([x], [x, x[::-1]]):
                tape = [b''.join(images[i] for i in w) for w in words]
                ans = trial(tape, profiles(words))
                assert ans['combined'][0] == ans['frequency'][0] == 'open' and ans['squares']
                examples += 1
    tests = 0
    cs = [(1, 0), (2, 0), (2, 1), (3, 1), (3, 2)]
    for w in alphabet:
        size, bins, raw = s.census([w])
        for rows in product(cs, repeat=3):
            brute = min((sum((k-1)*f for (k, _, _), (f, d) in zip(arr, rows))
                         for arr in permutations(bins.elements(), 3)
                         if all(c >= f and p >= d for (_, c, p), (f, d) in zip(arr, rows))), default=None)
            proof = s.solve(bins, rows)
            v.check(bins, rows, proof, size)
            assert proof.get('cost') == brute
            tests += 1
    bad = trial([b'aaabacb'], [(4, 1), (2, 1), (1, 0)])
    assert bad['frequency'] == ['open', 0] and bad['squares'] and bad['combined'] == ['shortage', 2, 1]
    assert trial([b'aaabcbc'], [(3, 0), (2, 1), (2, 1)])['combined'][0] == 'shortage'
    cost = trial([b'aaabcbcdc'], [(3, 1), (3, 0), (2, 1), (1, 0)])
    assert cost['combined'] == ['length', 2] and cost['squares']
    # A collision can defeat the test, or create a spurious second root.
    assert trial([b'aa', b'aa'], [(2, 1)]*2)['combined'][0] == 'shortage'
    assert trial([b'aaaa', b'aaaa'], [(2, 1)]*2)['combined'][0] == 'open'
    assert trial([b'abcabc'], [(2, 1)])['combined'] == ['open', 4]
    print('placement checks, planted checks, independent injections', count, examples, tests, limits.check())


def scale():
    rng = random.Random(19161216)
    words = [bytes(rng.randrange(20) for j in range(3+i%8)) for i in range(1154)]
    rows = [(sum(w.count(i) for w in words), sum(a == b == i for w in words for a, b in zip(w, w[1:])))
            for i in range(20)]
    for code in ([bytes([i]) for i in range(20)], [bytes([20, i]) if i<4 else bytes([i]) for i in range(20)],
                 [bytes(map(int, format(i, '05b'))) for i in range(20)]):
        tape = [b''.join(code[i] for i in w) for w in words]
        a, b = s.census(tape), v.recount(tape)
        assert a == b
        for _ in range(4):
            proof = s.assess(a, rows)
            v.verify(b, rows, proof)
            assert proof[0]['combined'][0] == 'open'
        print('invented size, bins', a[0], len(a[1]), limits.check())


if __name__ == '__main__':
    assert __debug__ and sys.argv[1:] in (['fixtures'], ['scale'])
    guard = limits.start()
    (fixtures if sys.argv[1] == 'fixtures' else scale)()
    guard.set()
