"""Exact sparse first/second-order Markov key score. No plaintext interpretation."""
from fractions import Fraction as F
from itertools import product, combinations


def count_streams(streams, K, order):
    if type(K) is not int or K < 1 or type(order) is not int or order not in (2, 3):
        raise ValueError('positive literal K and order 2/3')
    if not isinstance(streams, (list, tuple)):
        raise ValueError('stream list')
    counts = {}
    for s in streams:
        if not isinstance(s, (list, tuple)) or any(type(i) is not int or not 0 <= i < K for i in s):
            raise ValueError('literal alphabet IDs')
        terms = []
        if s:
            terms.append((s[0],))
        if order == 3 and len(s) > 1:
            terms.append(tuple(s[:2]))
        terms.extend(tuple(s[i:i+order]) for i in range(len(s)-order+1))
        for term in terms:
            counts[term] = counts.get(term, 0) + 1
    return counts


class ExactNgramKey:
    def __init__(self, counts, weights, K, order):
        if type(K) is not int or K < 1 or type(order) is not int or order not in (2, 3):
            raise ValueError('positive literal K and order 2/3')
        def valid_term(t):
            return isinstance(t, tuple) and 1 <= len(t) <= order and all(type(i) is int and 0 <= i < K for i in t)
        if not isinstance(counts, dict) or any(not valid_term(t) or type(n) is not int or n < 0 for t, n in counts.items()):
            raise ValueError('sparse nonnegative integer counts')
        expected = {t for n in range(1, order+1) for t in product(range(K), repeat=n)}
        if not isinstance(weights, dict) or set(weights) != expected or any(not valid_term(t) for t in weights):
            raise ValueError('complete weight table')
        if any(isinstance(v, bool) or not isinstance(v, (int, F)) or v <= 0 for v in weights.values()):
            raise ValueError('positive exact weights')
        self.K, self.order = K, order
        self.terms = tuple((t, n) for t, n in sorted(counts.items()) if n)
        self.weights = {t: F(w) for t, w in weights.items()}
        self.affected = {(a, b): tuple((t, n) for t, n in self.terms if a in t or b in t)
                         for a, b in combinations(range(K), 2)}

    def key(self, key):
        if not isinstance(key, (list, tuple)) or len(key) != self.K or any(type(i) is not int for i in key) or set(key) != set(range(self.K)):
            raise ValueError('complete literal bijection')
        return tuple(key)

    def score(self, key):
        key = self.key(key)
        score = F(1)
        for t, n in self.terms:
            score *= self.weights[tuple(key[i] for i in t)] ** n
        return score

    def swap_ratio(self, key, a, b):
        key = self.key(key)
        if type(a) is not int or type(b) is not int or not (0 <= a < self.K and 0 <= b < self.K) or a == b:
            raise ValueError('distinct literal IDs')
        a, b = sorted((a, b))
        new = list(key)
        new[a], new[b] = new[b], new[a]
        ratio = F(1)
        for t, n in self.affected[a, b]:
            ratio *= (self.weights[tuple(new[i] for i in t)] / self.weights[tuple(key[i] for i in t)]) ** n
        return ratio

    def best_swap(self, key):
        key = self.key(key)
        best, selected = F(1), None
        for a, b in combinations(range(self.K), 2):
            ratio = self.swap_ratio(key, a, b)
            if ratio > best:
                best, selected = ratio, (a, b)
        return selected, best

    def search(self, key, cap=100):
        key = self.key(key)
        if type(cap) is not int or cap < 0:
            raise ValueError('nonnegative literal cap')
        trajectory = [dict(key=list(key), ratio=F(1), pair=None)]
        for _ in range(cap):
            pair, ratio = self.best_swap(key)
            if pair is None:
                return dict(key=list(key), converged=True, trajectory=trajectory, score=self.score(key))
            new = list(key)
            a, b = pair
            new[a], new[b] = new[b], new[a]
            key = tuple(new)
            trajectory.append(dict(key=list(key), ratio=ratio, pair=list(pair)))
        pair, _ = self.best_swap(key)
        return dict(key=list(key), converged=pair is None, trajectory=trajectory,
                    score=self.score(key), cap_reached=pair is not None)
