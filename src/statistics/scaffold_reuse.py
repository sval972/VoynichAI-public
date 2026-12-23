"""Finite stock redistribution that preserves a productive law's scaffold mass."""

from collections import Counter, defaultdict
from functools import lru_cache
from math import exp, fsum, log, log1p


LAWS = ('BASE', 'WORD', 'CORE')


def marks(word):
    return int(word.startswith('q')), int(word.endswith('y'))


def interior(word):
    left, right = marks(word)
    return word[left:len(word) - right]


def decorations(word):
    """Return legal, unambiguous edge variants, including the original."""
    body = interior(word)
    if not body:
        return (word,)
    options = {word}
    for left in ('', 'q'):
        for right in ('', 'y'):
            candidate = left + body + right
            if interior(candidate) == body and marks(candidate) == (bool(left), bool(right)):
                options.add(candidate)
    return tuple(sorted(options))


def position(index, count):
    return 0 if index == 0 else 2 if index == count - 1 else 1


class Stock:
    """Fixed off-fold dictionary and two common productive word laws."""

    def __init__(self, vocabulary, key, components, q_rates, prior):
        self.vocabulary = frozenset(vocabulary)
        self.key = key
        self.components = components
        self.q_rates = q_rates
        self.prior = tuple(map(log, prior))
        self.probabilities = lru_cache(maxsize=150_000)(self._probabilities)
        self.decorations = lru_cache(maxsize=50_000)(decorations)
        self.q_masses = tuple(component.initial['q'] for component in components)
        masses = defaultdict(lambda: ([], []))
        for word in sorted(self.vocabulary):
            group = key(word)
            if group is not None:
                for values, probability in zip(masses[group], self.probabilities(word), strict=True):
                    values.append(probability)
        self.masses = {group: tuple(map(fsum, values)) for group, values in masses.items()}

    def _probabilities(self, word):
        return tuple(exp(component.word_log(word)) for component in self.components)

    def factor(self, component, role, preceding_y, q):
        target = self.q_rates[component][role, preceding_y]
        native = self.q_masses[component]
        return float(target / native if q else (1 - target) / (1 - native))


class Line:
    """Track the earlier words of one line, with no information from its future."""

    def __init__(self, stock):
        self.stock = stock
        self.words = []
        self.added = set()
        self.extra_masses = defaultdict(lambda: ([], []))
        self.literal = defaultdict(Counter)
        self.core = defaultdict(Counter)

    def observe(self, word):
        self.words.append(word)
        group = self.stock.key(word)
        if group is not None:
            self.literal[group][word] += 1
        for candidate in self.stock.decorations(word):
            key = self.stock.key(candidate)
            if key is None:
                continue
            self.core[key][candidate] += 1
            if candidate not in self.stock.vocabulary and candidate not in self.added:
                self.added.add(candidate)
                for values, probability in zip(self.extra_masses[key], self.stock.probabilities(candidate), strict=True):
                    values.append(probability)

    def contains(self, word):
        return word in self.stock.vocabulary or word in self.added

    def bucket(self, key):
        base = self.stock.masses.get(key, (0., 0.))
        return tuple(fsum((prior, *extra)) for prior, extra in zip(base, self.extra_masses[key], strict=True))

    def targets(self, key):
        return self.literal[key], self.core[key]


def direct_context(stock, prefix, key):
    """Audit by enumerating the prefix's support separately from the live state."""
    literal = Counter(word for word in prefix if stock.key(word) == key)
    core = Counter(candidate for donor in prefix for candidate in decorations(donor)
                   if stock.key(candidate) == key)
    extra = sorted(set(core) - stock.vocabulary)
    prior = stock.masses.get(key, (0., 0.))
    mass = tuple(fsum((prior[z], *(stock.probabilities(word)[z] for word in extra))) for z in range(2))
    return literal, core, mass, set(core)


def filter_word(state, word, role, posterior):
    stock = state.stock
    q, _ = marks(word)
    previous_y = marks(state.words[-1])[1] if state.words else -1
    weights = tuple(posterior[z] + log(stock.factor(z, role, previous_y, q)) for z in range(2))
    joint = tuple(weights[z] + stock.components[z].word_log(word) for z in range(2))
    scale = max(joint)
    normalizer = scale + log(fsum(exp(value - scale) for value in joint))
    base = exp(normalizer)
    assert base > 0
    return base, tuple(map(exp, weights)), tuple(value - normalizer for value in joint)


def event(state, word, role, posterior, audit=False):
    """Return base probability, two full-strength ratios, and the common filter update."""
    stock = state.stock
    base, weighted, updated = filter_word(state, word, role, posterior)
    key = stock.key(word)
    if key is None:
        return base, (1., 1.), updated, False
    if audit:
        literal, core, mass, extra = direct_context(stock, state.words, key)
        contained = word in stock.vocabulary or word in extra
    else:
        literal, core = state.targets(key)
        mass = state.bucket(key)
        contained = state.contains(word)
    transferable = bool(set(core) - set(literal))
    if not contained:
        return base, (1., 1.), updated, transferable
    bucket_probability = fsum(weighted[z] * mass[z] for z in range(2))
    ratios = tuple(bucket_probability * proposals[word] / (proposals.total() * base)
                   if proposals else 1. for proposals in (literal, core))
    return base, ratios, updated, transferable


def choose_index(weights, uniform):
    remaining = uniform * fsum(weights)
    for index, weight in enumerate(weights):
        remaining -= weight
        if remaining < 0:
            return index
    return len(weights) - 1


def sample(state, role, posterior, law, strength, rng, base_draw):
    """Draw the baseline then redirect within its finite stock cell."""
    z = choose_index(tuple(map(exp, posterior)), rng.random())
    preceding_y = marks(state.words[-1])[1] if state.words else -1
    q = int(rng.random() < state.stock.q_rates[z][role, preceding_y])
    word = base_draw(state.stock.components[z], q, rng)
    key = state.stock.key(word)
    if law != 'BASE' and key is not None and state.contains(word):
        proposals = state.targets(key)[LAWS.index(law) - 1]
        if proposals and rng.random() < strength:
            candidates = sorted(proposals)
            counts = [proposals[candidate] for candidate in candidates]
            replacement = candidates[choose_index(counts, rng.random())]
            assert state.stock.key(replacement) == key
            word = replacement
    _, _, updated = filter_word(state, word, role, posterior)
    state.observe(word)
    return word, updated


def strength_fit(ratios):
    """Maximize other-fold log likelihood with a common Beta(2,2) penalty."""
    changes = tuple(ratio - 1. for ratio in ratios if ratio != 1.)
    low, high = 0., 1.
    for _ in range(48):
        middle = (low + high) / 2
        derivative = fsum(change / (1 + middle * change) for change in changes)
        derivative += 1 / middle - 1 / (1 - middle)
        if derivative > 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def log_gain(ratio, strength):
    return log1p(strength * (ratio - 1.))
