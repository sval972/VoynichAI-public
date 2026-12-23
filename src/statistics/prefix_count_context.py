"""Reweight complete parse probabilities with shape-matched donor mixtures."""

from fractions import Fraction
from math import prod

BASE, PREFIX, PAGE = LAWS = ('BASE', 'PREFIX', 'PAGE')
DONOR_WEIGHT = Fraction(1, 128)


def roles(anchors, count):
    left, right = anchors
    return tuple('FIRST' if left and i == 0 else 'LAST' if right and i == count - 1 else 'BODY'
                 for i in range(count))


def forecasts(candidates, anchors, baseline, shapes, fit, prefix, page, audit=False):
    weights = {BASE: tuple(baseline), PREFIX: [], PAGE: []}
    type_counts = fit['type_counts']
    for words, probability in zip(candidates, baseline, strict=True):
        factors = {PREFIX: [], PAGE: []}
        for word, role in zip(words, roles(anchors, len(words)), strict=True):
            shape = shapes[word]
            if not prefix[shape] or not page[shape]:
                continue
            denominator = 2 * fit['length'][role, shape] + type_counts[shape]
            lexical = Fraction(2 * fit['word'][role, word] + 1, denominator)
            for law, stock in ((PREFIX, prefix), (PAGE, page)):
                donor = Fraction(stock[shape][word], stock[shape].total())
                if audit:
                    numerator = 127 * lexical + donor
                    factor = numerator / (128 * lexical)
                else:
                    factor = 1 - DONOR_WEIGHT + DONOR_WEIGHT * donor / lexical
                factors[law].append(factor)
        for law, seq in factors.items():
            weights[law].append(probability * prod(seq))
    output = {BASE: tuple(baseline)}
    for law in (PREFIX, PAGE):
        row = weights[law]
        if audit:
            output[law] = tuple(1 / sum(other / x for other in row) for x in row)
        else:
            output[law] = tuple(x / sum(row) for x in row)
    assert all(min(p) > 0 and sum(p) == 1 for p in output.values())
    return output
