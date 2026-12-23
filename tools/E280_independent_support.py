"""Literal/wildcard segmentation without producer channel or trie code."""
from functools import lru_cache

def recognizer(raw, units, bound):
    options = [tuple(len(u) for u in units if raw.startswith(u, i)) for i in range(len(raw))]
    low, high = [0] * (len(raw) + 1), [0] * (len(raw) + 1)
    for i in range(len(raw) - 1, -1, -1):
        low[i] = min([1 + low[i + 1]] + [1 + low[i + n] for n in options[i]])
        high[i] = max([1 + high[i + 1]] + [bound + high[i + n] for n in options[i]])
    def supports(word):
        @lru_cache(None)
        def visit(i, j):
            remaining = len(word) - j
            if remaining < low[i] or remaining > high[i]:
                return False
            if i == len(raw):
                return j == len(word)
            if j < len(word) and raw[i] == word[j] and visit(i + 1, j + 1):
                return True
            return any(visit(i + n, j + k) for n in options[i]
                       for k in range(1, min(bound, remaining) + 1))
        return visit(0, 0)
    return supports

def fixtures():
    from itertools import product
    checks = 0
    for units, bound in [(('x', 'xy'), 2), (('a', 'aa'), 3), (('ü', 'xy'), 1)]:
        for n in range(5):
            for letters in product('ab', repeat=n):
                word = ''.join(letters)
                outputs = set()
                stack = [(0, '')]
                while stack:
                    i, raw = stack.pop()
                    if i == n:
                        outputs.add(raw)
                        continue
                    stack.append((i + 1, raw + word[i]))
                    stack.extend((i + k, raw + u) for k in range(1, min(bound, n - i) + 1) for u in units)
                for raw in outputs | {'', 'zz', 'xyx', 'aaaaa'}:
                    assert recognizer(raw, units, bound)(word) == (raw in outputs), (word, raw)
                    checks += 1
    return checks
