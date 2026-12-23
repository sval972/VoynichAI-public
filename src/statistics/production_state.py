"""Latent line preferences with matched single-word scaffold probabilities."""

from collections import defaultdict
from hashlib import sha256
from math import exp, fsum, log, log1p, tanh

from src.statistics import scaffold_reuse as baseline


LAWS = ('BASE', 'GRAMMAR', 'PLACEBO')
GRID = (0., .125, .25, .5, .75)
RATE_TOLERANCE = 1e-10


def order_key(word):
    return sha256(b'E1579-production-placebo\x00' + word.encode()).digest(), word


class Bucket:
    def __init__(self, words, weights, feature, audit=False):
        self.words, self.weights = tuple(words), tuple(weights)
        total = fsum(weights)
        marked = fsum(w for s, w in zip(words, weights, strict=True) if feature[s])
        assert 0 < marked < total
        center = marked / total
        rank = sorted(range(len(words)), key=lambda i: order_key(words[i]))
        allocation = [0.] * len(words)
        if audit:
            end = 0.
            for i in rank:
                start, end = end, end + weights[i]
                allocation[i] = min(weights[i], max(0., min(end, marked)-start))
        else:
            remaining = marked
            for i in rank:
                allocation[i] = min(weights[i], max(0., remaining))
                remaining -= allocation[i]
        assert abs(fsum(allocation)-marked) <= 1e-12 * total
        self.coefficients = {
            'GRAMMAR': tuple(float(feature[s])-center for s in words),
            'PLACEBO': tuple(part/w-center for part,w in zip(allocation, weights, strict=True)),
        }
        for values in self.coefficients.values():
            assert abs(fsum(w*c for w,c in zip(weights, values, strict=True))) <= 1e-12 * total
        self.by_word = {word: {law: self.coefficients[law][i] for law in LAWS[1:]}
                        for i,word in enumerate(words)}

    def tilted(self, law, strength, sign):
        return [weight*(1+strength*sign*value)
                for weight,value in zip(self.weights, self.coefficients[law], strict=True)]


class Template:
    def __init__(self, stock, feature, audit=False):
        self.stock = stock
        grouped = defaultdict(list)
        for word in sorted(stock.vocabulary):
            key = stock.key(word)
            if key is not None and feature(word) is not None:
                grouped[key].append(word)
        self.tables = ({}, {})
        self.word_buckets = ({}, {})
        for key, words in grouped.items():
            labels = {word: feature(word) for word in words}
            if len(set(labels.values())) != 2:
                continue
            probabilities = list(zip(*(stock.probabilities(word) for word in words), strict=True))
            for z, weights in enumerate(probabilities):
                bucket = Bucket(words, weights, labels, audit)
                self.tables[z][key] = bucket
                self.word_buckets[z].update({word: bucket for word in words})

    def features(self, word, probability, weights):
        values = self.stock.probabilities(word)
        return tuple(fsum(weights[z]*values[z]*self.word_buckets[z][word].by_word[word][law]
                          for z in range(2) if word in self.word_buckets[z]) / probability
                     for law in LAWS[1:])


def line_features(words, template, posterior):
    state = baseline.Line(template.stock)
    features = []
    for i, word in enumerate(words):
        role = baseline.position(i, len(words))
        probability, weights, posterior = baseline.filter_word(state, word, role, posterior)
        features.append(template.features(word, probability, weights))
        state.words.append(word)
    return features, posterior


def logsum(left, right):
    high, low = max(left, right), min(left, right)
    return high + log1p(exp(low-high))


def gains(features, strength, audit=False):
    """Log score relative to BASE, integrating the same fair sign all line."""
    if audit:
        plus, minus, earlier = 0., 0., 0.
        for x in features:
            plus += log1p(strength*x)
            minus += log1p(-strength*x)
            current = logsum(plus, minus)-log(2)
            yield current-earlier
            earlier = current
    else:
        half_log_odds = 0.
        for x in features:
            tilt = strength*x
            yield log1p(tilt*tanh(half_log_odds))
            half_log_odds += (log1p(tilt)-log1p(-tilt))/2


def fit_strength(lines, audit=False):
    candidates = []
    for strength in GRID:
        values = []
        for line in lines:
            one, two = zip(*line, strict=True)
            values.append(logsum(fsum(gains(one, strength, audit)),
                                 fsum(gains(two, strength, audit)))-log(2))
        candidates.append(fsum(values))
    top = max(candidates)
    return next(x for x,y in zip(GRID,candidates,strict=True) if top-y <= RATE_TOLERANCE), candidates


class Generator:
    def __init__(self, template, law, strength, draw):
        self.template, self.law, self.strength, self.draw = template, law, strength, draw
        self.weights = {}
        if law != 'BASE' and strength:
            for z, table in enumerate(template.tables):
                for bucket in table.values():
                    for sign in (-1,1):
                        self.weights[z,bucket,sign] = bucket.tilted(law, strength, sign)

    def sample(self, count, posterior, rng):
        stock = self.template.stock
        state = baseline.Line(stock)
        sign = 2*rng.randrange(2)-1 if self.weights else 0
        for i in range(count):
            z = baseline.choose_index(tuple(map(exp, posterior)), rng.random())
            role = baseline.position(i, count)
            previous_y = baseline.marks(state.words[-1])[1] if i else -1
            q = int(rng.random() < stock.q_rates[z][role, previous_y])
            word = self.draw(stock.components[z], q, rng)
            if sign and word in self.template.word_buckets[z]:
                bucket = self.template.word_buckets[z][word]
                word = bucket.words[baseline.choose_index(self.weights[z,bucket,sign], rng.random())]
            _, _, posterior = baseline.filter_word(state, word, role, posterior)
            state.words.append(word)
        return state.words, posterior
