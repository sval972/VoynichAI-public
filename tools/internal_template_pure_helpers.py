"""Verbatim-AST pure helpers, separated from historical experiment startup I/O.

Only FreshHurdleKernel's base reference is resolved directly to the identical
src.statistics.return_hurdle.HurdleKernel. No scientific function body changes.
"""
from collections import Counter, defaultdict
from itertools import combinations
from math import comb, fsum
import numpy as np
from src.statistics.return_hurdle import HurdleKernel
from tools import pair_class_accounting as pairs
study = pairs

class LiteralMemory:
    """Recompute eligible complete occurrences from absolute saved start addresses."""

    def __init__(self):
        self.history = []
        self.total = 0

    def observe(self, word, separator):
        self.history.append((self.total, word))
        self.total += len(word) + int(separator)

    def word_counts(self, width):
        cutoff = self.total - 512
        return Counter((word for start, word in self.history if start >= cutoff and len(word) == width))

class FreshHurdleKernel(HurdleKernel):
    """Use the existing vector of known-word masses for the same conditional law."""

    def fresh_draw(self, unknown, seen, pool, rng):
        if not unknown and (not seen):
            fresh = self.kernel.fresh
            words = fresh.group['words']
            keep = [i for i, word in enumerate(words) if word not in pool]
            assert keep
            logs = fresh.known_logs[keep]
            weights = np.exp(logs - np.max(logs))
            return rng.choices([words[i] for i in keep], weights=weights, k=1)[0]
        return super().fresh_draw(unknown, seen, pool, rng)

def opportunity_inference(book, model, seed, audit=False, budget=lambda: None):
    groups = sorted(book)
    cells = sorted({key for group in groups for counted in [book[group]['observed_pairs']] + [r['pairs'] for r in book[group]['generation'][model]] for key in counted['cells']}, key=lambda k: tuple(map(int, k.split('_'))))
    values = np.zeros((len(groups), 4, len(cells)))
    for gi, group in enumerate(groups):
        row = book[group]
        actual = row['observed_pairs']
        denominator = actual['all_pairs']
        assert denominator > 0
        generated = [x['pairs'] for x in row['generation'][model]]
        assert len(generated) == 19 and all((x['all_pairs'] == denominator for x in generated))
        for ci, key in enumerate(cells):
            n, y = actual['cells'].get(key, [0, 0])
            values[gi, 0, ci], values[gi, 1, ci] = (n / denominator, y / denominator)
            values[gi, 2, ci] = fsum((x['cells'].get(key, [0, 0])[0] for x in generated)) / 19 / denominator
            values[gi, 3, ci] = fsum((x['cells'].get(key, [0, 0])[1] for x in generated)) / 19 / denominator
    support = dict(groups=len(groups), records=sum((x['records'] for x in book.values())), same_width_groups=sum((x['observed_pairs']['same_width_pairs'] > 0 for x in book.values())), observed_near_pairs=sum((x['observed_pairs']['near_pairs'] for x in book.values())))
    support['passes'] = min(support['groups'], support['same_width_groups']) >= 20 and support['records'] >= 200 and (support['observed_near_pairs'] >= 50)
    if not support['passes']:
        return dict(status='UNASSESSABLE', support=support)
    point = pairs.components(values, list(range(len(groups))), audit, True, cells)
    deletions = {group: pairs.components(values, [i for i in range(len(groups)) if i != gi], audit) for gi, group in enumerate(groups)}
    draws = pairs.draw_indices(len(groups), seed)
    samples = []
    for i, indices in enumerate(draws):
        samples.append(pairs.components(values, indices, audit)['residual'])
        if i % 100 == 0:
            budget()
    interval = [pairs.quantile([x[0] for x in samples], 0.025), pairs.quantile([x[1] for x in samples], 0.975)]
    return dict(status=pairs.decision(point, deletions, interval), support=support, point=point, deletions=deletions, range=interval, residual_samples=samples, cells=cells, group_order=groups, margin=0.002, guard=1e-09, variable_width_opportunities=True)

def indexed_counts(texts, stock):
    cells = {}
    records = words = unfamiliar = all_pairs = 0
    for text in texts:
        tokens = text.split(' ')
        counts = Counter(tokens)
        width_counts, buckets = (defaultdict(lambda: [0, 0]), defaultdict(list))
        records += 1
        words += len(tokens)
        unfamiliar += sum((count for word, count in counts.items() if word not in stock))
        all_pairs += comb(len(tokens), 2)
        for word, count in counts.items():
            unknown = int(word not in stock)
            width_counts[len(word)][unknown] += count
            for position in range(len(word)):
                buckets[len(word), position, word[:position], word[position + 1:]].append((word, count, unknown))
        for width, (known, novel) in width_counts.items():
            for kind, n in enumerate((comb(known, 2), known * novel, comb(novel, 2))):
                if n:
                    cells.setdefault(study.cell_key(width, kind), [0, 0])[0] += n
        for (width, position, prefix, suffix), members in buckets.items():
            for left, right in combinations(members, 2):
                assert left[0] != right[0]
                key = study.cell_key(width, left[2] + right[2])
                cells[key][1] += left[1] * right[1]
    cells = dict(sorted(cells.items()))
    return dict(records=records, words=words, unfamiliar=unfamiliar, all_pairs=all_pairs, same_width_pairs=sum((row[0] for row in cells.values())), near_pairs=sum((row[1] for row in cells.values())), cells=cells)
