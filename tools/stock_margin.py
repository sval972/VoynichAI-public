"""Finite graph language and conservative exact-margin counterinventory search."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from random import Random

from tools.three_stock_bounds import dual, splits


def layers(words):
    graph = {}
    for word in words:
        edges = graph.setdefault(len(word), [defaultdict(set) for _ in range(len(word) + 1)])
        for layer, (left, right) in zip(edges, zip("^" + word, word + "$")):
            layer[left].add(right)
    return graph


def path_count(edges):
    counts = {"^": 1}
    for layer in edges:
        after = Counter()
        for a, count in counts.items():
            for b in layer[a]:
                after[b] += count
        counts = after
    return counts["$"]


def paths(edges, start, end):
    # Every state in this layered graph came from a complete observed path.
    if start == end:
        yield ""
        return
    def extend(prefix, layer):
        if layer == end:
            yield prefix
        else:
            for sign in sorted(edges[layer][prefix[-1]]):
                yield from extend(prefix + sign, layer + 1)
    starts = {b for values in edges[start].values() for b in values}
    for sign in sorted(starts):
        yield from extend(sign, start + 1)


def fixed_cut(graph, limit=25000):
    stocks = [set(), set(), set()]
    for length, edges in sorted(graph.items()):
        cuts = (0, length // 3, (2 * length + 1) // 3, length)
        for role, (a, b) in enumerate(zip(cuts, cuts[1:])):
            for piece in paths(edges, a, b):
                stocks[role].add(piece)
                if len(stocks[role]) > limit:
                    return None
    return [sorted(s) for s in stocks]


def universal(graph, stocks):
    """Count the distinct reconstructable graph words; avoid enumerating a huge graph."""
    total = sum(map(path_count, graph.values()))
    if total > len(stocks[0]) * len(stocks[1]) * len(stocks[2]):
        return False
    covered = set()
    for a, b, c in product(*stocks):
        word = a + b + c
        if len(word) in graph and all(y in layer.get(x, ()) for layer, (x, y) in
                zip(graph[len(word)], zip("^" + word, word + "$"))):
            covered.add(word)
    return len(covered) == total


def exchange(original, seed, sweeps=8):
    words = set(original)
    rng = Random(seed)
    accepted = 0
    for sweep in range(sweeps):
        positions = list(range(1, max(map(len, words)) - 1))
        rng.shuffle(positions)
        for i in positions:
            bins = defaultdict(list)
            for word in sorted(words):
                if i + 1 < len(word):
                    bins[len(word), word[i]].append(word)
            for group in bins.values():
                rng.shuffle(group)
                for left, right in zip(group[::2], group[1::2]):
                    a = left[:i + 1] + right[i + 1:]
                    b = right[:i + 1] + left[i + 1:]
                    if a != b and a not in words and b not in words:
                        words.difference_update((left, right))
                        words.update((a, b))
                        accepted += 1
    return sorted(words), accepted


def lower_witness(words, rounds):
    proposal = dual(words, [splits(w) for w in words], rounds=rounds)
    return {"lower": proposal["lower"][0], "charges": proposal["prices"].get(0, [])}


def planted():
    # Each dictionary has 25 three-sign pieces. The common middle allows tail exchanges.
    roles = [[chr(0xe000 + r*64 + j) + str(r) + chr(0xe020 + r*64 + j)
              for j in range(25)] for r in range(3)]
    words = sorted(map("".join, product(*roles)), key=lambda w: sha256(w.encode()).digest())
    return sorted(words[:1733]), roles
