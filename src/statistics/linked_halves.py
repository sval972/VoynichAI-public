"""Normalized hidden single/pair emissions with exactly matched half margins."""

from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
from math import exp, fsum, lcm, log, log1p

from src.statistics import scaffold_reuse as baseline


LAWS = ('BASE', 'LINK', 'UNLINK')
GRID = (0., .01, .025, .05, .10, .20, .40)
ZERO = float('-inf')
RATE_TIE_TOLERANCE = 1e-10


class IntegerDraw:
    def __init__(self, counts):
        self.items = tuple(sorted(counts))
        self.ends = tuple(accumulate(counts[item] for item in self.items))
        assert self.ends and self.ends[-1] > 0

    def draw(self, rng):
        return self.items[bisect_right(self.ends, rng.randrange(self.ends[-1]))]


class PairCell:
    def __init__(self, pairs):
        self.pairs = pairs
        self.left, self.right = Counter(), Counter()
        for (left, right), count in pairs.items():
            self.left[left] += count
            self.right[right] += count
        self.total = pairs.total()
        self.pair_draw = IntegerDraw(pairs)
        self.left_draw = IntegerDraw(self.left)
        self.right_draw = IntegerDraw(self.right)


class Catalogue:
    def __init__(self, counts, key, audit=False):
        self.key = key
        scale = lcm(*(len(word)-1 for word in counts if len(word) > 1))
        grouped = defaultdict(Counter)
        skipped = 0
        for word, count in sorted(counts.items()):
            if len(word) < 2:
                continue
            weight = count * (scale // (len(word)-1))
            positions = range(1, len(word)) if not audit else reversed(range(1, len(word)))
            for cut in positions:
                a, b = word[:cut], word[cut:]
                keys = key(a), key(b)
                if None in keys:
                    skipped += weight
                else:
                    grouped[keys][a, b] += weight
        self.cells = {k: PairCell(v) for k, v in sorted(grouped.items())}
        self.left = Counter()
        self.q_totals = [0, 0]
        by_q = (Counter(), Counter())
        for keys, cell in self.cells.items():
            q = keys[0][2]
            self.left.update(cell.left)
            self.q_totals[q] += cell.total
            by_q[q][keys] = cell.total
        self.admitted = all(self.q_totals)
        self.skipped_mass_integer = skipped
        self.scale = scale
        self.q_draws = tuple(IntegerDraw(c) for c in by_q) if self.admitted else ()

    def distinguishes(self, a, b):
        cell = self.cells.get((self.key(a), self.key(b)))
        return cell is not None and len(cell.pairs) < len(cell.left)*len(cell.right)

    def probabilities(self, a, b):
        """Left marginal and two pair probabilities, conditional on left q."""
        q = int(a.startswith('q'))
        normalizer = self.q_totals[q]
        assert normalizer > 0
        left = self.left[a] / normalizer
        cell = self.cells.get((self.key(a), self.key(b)))
        if cell is None:
            return left, 0., 0.
        linked = cell.pairs[a, b] / normalizer
        unlinked = cell.left[a]*cell.right[b] / (cell.total*normalizer)
        return left, linked, unlinked

    def draw(self, q, law, rng):
        cell = self.cells[self.q_draws[q].draw(rng)]
        if law == 'LINK':
            return cell.pair_draw.draw(rng)
        assert law == 'UNLINK'
        return cell.left_draw.draw(rng), cell.right_draw.draw(rng)


def logsum(*values):
    scale = max(values)
    return scale + log(fsum(exp(value-scale) for value in values)) if scale != ZERO else ZERO


def as_log(probability):
    return log(probability) if probability else ZERO


@dataclass(frozen=True)
class Emissions:
    single: tuple
    left: tuple
    linked: tuple
    unlinked: tuple

    def pair(self, law):
        return self.linked if law == 'LINK' else self.unlinked


def prefixes(emissions, law, rate, audit=False, complete_only=False):
    """Charge every visible prefix, including one that ends inside a pair."""
    single = emissions.single
    n = len(single)
    assert n and 0 <= rate < 1 and len(emissions.left) == n-1
    if not rate or law == 'BASE':
        values = [0.]
        for probability in single:
            values.append(values[-1] + probability)
        return values[-1] if complete_only else values
    pair = emissions.pair(law)
    log_pair, log_single = log(rate), log1p(-rate)
    if audit:
        ends = [n] if complete_only else range(1, n+1)
        result = [0.]
        for end in ends:
            suffix = [ZERO]*(end+1)
            suffix[end] = 0.
            for i in range(end-1, -1, -1):
                one = single[i] + suffix[i+1] + (log_single if i+1 < n else 0.)
                two = ZERO
                if i+1 < n:
                    two = log_pair + (pair[i]+suffix[i+2] if i+2 <= end else emissions.left[i])
                suffix[i] = logsum(one, two)
            result.append(suffix[0])
        return result[-1] if complete_only else result

    closed = [0.] + [ZERO]*n
    for i, probability in enumerate(single):
        one = probability + closed[i] + (log_single if i+1 < n else 0.)
        closed[i+1] = logsum(closed[i+1], one)
        if i+1 < n:
            closed[i+2] = logsum(closed[i+2], closed[i]+log_pair+pair[i])
    if complete_only:
        return closed[-1]
    return [0.] + [logsum(closed[j], closed[j-1]+log_pair+emissions.left[j-1])
                    for j in range(1, n)] + [closed[-1]]


def fit_rate(lines, audit=False):
    """One shared nuisance choice from the symmetric off-fold line mixture."""
    reference = [fsum(line.single) for line in lines]
    values = []
    for rate in GRID:
        total = fsum(logsum(prefixes(line, 'LINK', rate, audit, True),
                            prefixes(line, 'UNLINK', rate, audit, True)) - log(2) - single
                     for line, single in zip(lines, reference, strict=True))
        values.append(total)
    best = max(values)
    winner = next(i for i, value in enumerate(values) if best - value <= RATE_TIE_TOLERANCE)
    return GRID[winner], values


def line_emissions(words, stock, catalogues, posterior):
    """Compute each potential block mass using only its causal prefix."""
    state = baseline.Line(stock)
    single, left, linked, unlinked = [], [], [], []
    for i, word in enumerate(words):
        role = baseline.position(i, len(words))
        previous_y = baseline.marks(words[i - 1])[1] if i else -1
        q, _ = baseline.marks(word)
        if i + 1 < len(words):
            weighted = []
            for z, catalogue in enumerate(catalogues):
                q_rate = stock.q_rates[z][role, previous_y]
                weight = exp(posterior[z]) * (q_rate if q else 1 - q_rate)
                weighted.append([weight * mass for mass in catalogue.probabilities(word, words[i + 1])])
            for column, target in zip(zip(*weighted, strict=True), (left, linked, unlinked), strict=True):
                target.append(as_log(fsum(column)))
        probability, _, posterior = baseline.filter_word(state, word, role, posterior)
        single.append(log(probability))
        state.words.append(word)
    return Emissions(tuple(single), tuple(left), tuple(linked), tuple(unlinked)), posterior


def sample_line(count, stock, catalogues, posterior, law, rate, rng, base_draw):
    state = baseline.Line(stock)
    while len(state.words) < count:
        i = len(state.words)
        pair = law != 'BASE' and rate > 0 and i + 1 < count and rng.random() < rate
        z = baseline.choose_index(tuple(map(exp, posterior)), rng.random())
        role = baseline.position(i, count)
        previous_y = baseline.marks(state.words[-1])[1] if i else -1
        q = int(rng.random() < stock.q_rates[z][role, previous_y])
        block = catalogues[z].draw(q, law, rng) if pair else (base_draw(stock.components[z], q, rng),)
        for word in block:
            role = baseline.position(len(state.words), count)
            _, _, posterior = baseline.filter_word(state, word, role, posterior)
            state.words.append(word)
    return state.words, posterior
