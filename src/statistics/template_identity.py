"""Compact integer template cells and log-posterior identity-only production."""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import fsum, gcd, log, log1p

import numpy as np

from src.statistics.hurdle_edge_cells_fast import fast_hurdle_cell_log_mass
from src.statistics.vocabulary_tilt import log_sum


class ConstructionLimit(RuntimeError):
    pass


class ConstructionBudget:
    LIMITS = dict(families=100000, assignments=1000000, signature_chars=32000000,
                  mask_chars=64000000, audit_pair_chars=64000000)

    def __init__(self, check=lambda: None):
        self.used = Counter()
        self.check = check

    def charge(self, key, amount):
        if self.used[key]+amount > self.LIMITS[key]:
            raise ConstructionLimit(key+' whole-package construction bound')
        self.used[key] += amount
        self.check()


def key_for(word, i, j):
    return len(word), i, j, word[:i], word[i+1:j], word[j+1:]


def candidate_masks(counts, audit, budget):
    candidates = set()
    if audit:
        grouped = defaultdict(list)
        for w in sorted(counts):
            if len(w) >= 4:
                grouped[len(w), w[0], w[-1]].append(w)
        for group in grouped.values():
            for a, b in combinations(group, 2):
                changed = []
                for position, (left, right) in enumerate(zip(a, b)):
                    budget.charge('audit_pair_chars', 1)
                    if left != right:
                        changed.append(position)
                        if len(changed) == 3:
                            break
                if len(changed) == 2:
                    budget.charge('mask_chars', len(a))
                    candidates.add(key_for(a, *changed))
    else:
        signatures = defaultdict(list)
        for w in sorted(counts):
            for i in range(1, len(w)-1):
                budget.charge('signature_chars', len(w))
                signatures[len(w), i, w[:i], w[i+1:]].append(w)
        sites = defaultdict(set)
        for (_, i, _, _), words in signatures.items():
            if len(words) >= 2:
                for w in words:
                    sites[w].add(i)
        for w, positions in sites.items():
            for i, j in combinations(sorted(positions), 2):
                budget.charge('mask_chars', len(w))
                candidates.add(key_for(w, i, j))
    return candidates


class TemplateIndex:
    def __init__(self, counts, audit=False, budget=None):
        assert counts and all(isinstance(n, int) and n > 0 for n in counts.values())
        assert sum(counts.values()) <= 17676 and all(1 <= len(w) <= 512 and ' ' not in w for w in counts)
        budget = budget or ConstructionBudget()
        self.stock = frozenset(counts)
        candidates = candidate_masks(counts, audit, budget)
        positions = defaultdict(set)
        for width, i, j, *_ in candidates:
            positions[width].add((i, j))
        matches = defaultdict(list)
        for w in sorted(counts):
            for i, j in sorted(positions[len(w)]):
                budget.charge('mask_chars', len(w))
                key = key_for(w, i, j)
                if key in candidates:
                    matches[key].append(w)
        self.families, self.by_word, self.by_edge = [], defaultdict(list), defaultdict(list)
        fitting_membership = defaultdict(list)
        for key, words in sorted(matches.items()):
            width, i, j, head, middle, tail = key
            rows, columns = defaultdict(set), defaultdict(set)
            left, right = Counter(), Counter()
            for w in words:
                rows[w[i]].add(w[j]);columns[w[j]].add(w[i])
                left[w[i]] += counts[w];right[w[j]] += counts[w]
            if not any(len(rows[w[i]]) >= 2 and len(columns[w[j]]) >= 2 for w in words):
                continue
            budget.charge('families', 1)
            budget.charge('assignments', len(left)*len(right))
            numerators = {head+a+middle+b+tail: int(left[a])*int(right[b])
                          for a, b in product(sorted(left), sorted(right))}
            total = sum(counts[w] for w in words)
            assert sum(numerators.values()) == total**2
            family = dict(key=key, left=dict(sorted(left.items())), right=dict(sorted(right.items())),
                          denominator=total**2, numerators=numerators, fitting_words=words)
            fi = len(self.families);self.families.append(family)
            self.by_edge[width, words[0][0], words[0][-1]].append(fi)
            for w, n in numerators.items():
                self.by_word[w].append((fi, n))
            for w in words:
                fitting_membership[w].append(fi)
        weights = np.zeros(len(self.families))
        for w, indices in fitting_membership.items():
            for fi in indices:
                weights[fi] += counts[w]/len(indices)
        self.prior = weights/weights.sum() if len(weights) else weights
        self.class_totals = np.zeros((2, len(self.families)), dtype=np.int64)
        for fi, f in enumerate(self.families):
            for w, n in f['numerators'].items():
                self.class_totals[int(w not in self.stock), fi] += n

    def cell_totals(self, word, pool, audit=False):
        u, seen = int(word not in self.stock), word in pool
        ids = self.by_edge.get((len(word), word[0], word[-1]), ())
        totals = np.zeros(len(self.families), dtype=np.int64)
        if audit:
            for fi in ids:
                totals[fi] = sum(n for w, n in self.families[fi]['numerators'].items()
                    if int(w not in self.stock) == u and (w in pool) == seen)
        else:
            seen_totals = np.zeros(len(self.families), dtype=np.int64)
            for w in pool:
                assert int(w not in self.stock) == u
                for fi, n in self.by_word.get(w, ()):
                    seen_totals[fi] += n
            for fi in ids:
                totals[fi] = seen_totals[fi] if seen else self.class_totals[u, fi]-seen_totals[fi]
        assert np.all(totals >= 0)
        return totals

    def definition(self):
        return dict(families=[{k:v for k,v in f.items() if k != 'numerators'} for f in self.families],
                    prior=self.prior.tolist(), expanded_assignments=sum(len(f['numerators']) for f in self.families),
                    fitting_stock_unchanged=True, integer_cell_sums=True)


class LogTemplateState:
    def __init__(self, prior):
        prior = np.asarray(prior, dtype=float)
        assert prior.ndim == 1 and (not len(prior) or np.all(prior > 0))
        self.log_prior = np.log(prior/prior.sum()) if len(prior) else prior.copy()
        self.reset()

    def reset(self):
        self.log_weights = self.log_prior.copy()

    def draw(self, rng):
        if not len(self.log_weights):
            return None
        weights = np.exp(self.log_weights-float(self.log_weights.max()))
        cumulative = np.cumsum(weights)
        total = float(cumulative[-1])
        needle = min(rng.random()*total, float(np.nextafter(total, -np.inf)))
        selected = int(np.searchsorted(cumulative, needle, side='right'))
        assert selected < len(weights) and weights[selected] > 0
        return selected


class TemplateIdentityLaw:
    def __init__(self, baseline, index, state, alpha, audit=False, counters=None):
        assert 0 < alpha < 1
        assert index.stock == frozenset(baseline.kernel.stock)
        self.baseline, self.index, self.state = baseline, index, state
        self.alpha, self.audit, self.counters = alpha, audit, counters
        self.cache = {}
        self.closed = False

    def _point(self, word):
        assert not self.closed, 'Create a new word snapshot after observing its final identity'
        if word in self.cache:
            return self.cache[word]
        base = float(self.baseline.log_probability(word))
        if not len(self.index.families):
            value = base, self.state.log_weights.copy(), False
            self.cache[word] = value
            return value
        u = int(word not in self.index.stock)
        pool = self.baseline.parts(u)[0]
        totals = self.index.cell_totals(word, pool, self.audit)
        available = np.flatnonzero(totals)
        memberships = self.index.by_word.get(word, ())
        # No target membership => no boundary-mass calculation is needed.
        cell = fast_hurdle_cell_log_mass(self.baseline, word, self.audit, self.counters) if memberships else None
        relative = np.zeros(len(self.index.families))
        relative[available] = log1p(-self.alpha)
        for fi, n in memberships:
            assert totals[fi] > 0
            relative[fi] = np.logaddexp(log1p(-self.alpha),
                log(self.alpha)+cell-base+log(n)-log(int(totals[fi])))
        if self.audit:
            experts = np.full(len(relative), base)
            experts[available] = base+log1p(-self.alpha)
            for fi, n in memberships:
                experts[fi] = np.logaddexp(base+log1p(-self.alpha),
                    log(self.alpha)+cell+log(n)-log(int(totals[fi])))
            joint = self.state.log_weights+experts
            probability = log_sum(joint)
            posterior = joint-probability
        else:
            joint = self.state.log_weights+relative
            normalizer = log_sum(joint)
            probability = base+normalizer
            posterior = joint-normalizer
        assert np.isfinite(probability) and probability <= 1e-8 and np.all(np.isfinite(posterior))
        value = probability, posterior, bool(len(available))
        self.cache[word] = value
        return value

    def log_probability(self, word):
        return self._point(word)[0]

    def observe(self, word):
        probability, posterior, _ = self._point(word)
        self.state.log_weights = posterior.copy()
        self.closed = True
        return probability

    def draw(self, rng):
        assert not self.closed
        provisional = self.baseline.draw(rng)
        fi = self.state.draw(rng)
        if fi is None or rng.random() >= self.alpha:
            return provisional
        u = int(provisional not in self.index.stock)
        pool = self.baseline.parts(u)[0]
        selected = [(w,n) for w,n in self.index.families[fi]['numerators'].items()
                    if len(w) == len(provisional) and w[0] == provisional[0] and w[-1] == provisional[-1]
                    and int(w not in self.index.stock) == u and (w in pool) == (provisional in pool)]
        if not selected:
            return provisional
        words, weights = zip(*sorted(selected))
        return rng.choices(words, weights=weights, k=1)[0]


def prior_proposal_log_mass(baseline, index, word, audit=False, counters=None):
    """Unsmoothed WORD_RESET proposal used to cache the common alpha fit."""
    base = float(baseline.log_probability(word))
    if not len(index.families):
        return base
    u = int(word not in index.stock)
    totals = index.cell_totals(word, baseline.parts(u)[0], audit)
    terms = [log(float(index.prior[fi]))+base for fi in range(len(index.families)) if not totals[fi]]
    memberships = index.by_word.get(word, ())
    if memberships:
        cell = fast_hurdle_cell_log_mass(baseline, word, audit, counters)
        for fi, n in memberships:
            assert totals[fi] > 0
            terms.append(log(float(index.prior[fi]))+cell+log(n)-log(int(totals[fi])))
    return log_sum(terms)


def variable_opportunity(baseline, index, word, audit=False):
    """Structural expert disagreement in the paid cell, not a target-hit gate."""
    if len(index.families) < 2:
        return False
    u = int(word not in index.stock)
    pool = baseline.parts(u)[0]
    seen = word in pool
    totals = index.cell_totals(word, pool, audit)
    active = np.flatnonzero(totals)
    if not len(active):
        return False
    signatures = set()
    representative = None
    for fi in active:
        selected = [(w,n) for w,n in index.families[fi]['numerators'].items()
                    if int(w not in index.stock)==u and (w in pool)==seen]
        divisor = 0
        for _,n in selected:
            divisor = gcd(divisor,n)
        signature = tuple((w,n//divisor) for w,n in sorted(selected))
        signatures.add(signature)
        representative = selected
        if len(signatures) > 1:
            return True
    if len(active) == len(index.families):
        return False  # Every expert has the same conditional distribution.
    # Inactive experts use B. A support difference proves disagreement without
    # evaluating actual target identity or requiring it to hit a family.
    edge = lambda w: len(w)==len(word) and w[0]==word[0] and w[-1]==word[-1]
    if seen:
        baseline_support = sum(edge(w) for w in pool)
    elif not u:
        baseline_support = sum(edge(w) and w not in pool for w in index.stock)
    else:
        possible = baseline.kernel.fresh.rows.glyphs**max(0,len(word)-2)
        baseline_support = possible-sum(edge(w) for w in index.stock)-sum(edge(w) for w in pool)
    assert baseline_support >= len(representative)
    if baseline_support > len(representative):
        return True
    cell = fast_hurdle_cell_log_mass(baseline,word,audit)
    total = sum(n for _,n in representative)
    return any(abs((baseline.log_probability(w)-cell)-(log(n)-log(total)))>1e-10
               for w,n in representative)


def fit_alpha(log_pairs, weights):
    """Twelve bisections of a strictly concave Beta(2,2) mixture objective."""
    assert len(log_pairs) == len(weights) and log_pairs and min(weights) > 0
    data = np.asarray(log_pairs, dtype=float)
    assert data.shape == (len(weights),2) and np.all(np.isfinite(data[:,0]))
    assert np.all(np.isfinite(data[:,1]) | np.isneginf(data[:,1]))
    shifts = data.max(axis=1)
    b, g = np.exp(data[:,0]-shifts), np.exp(data[:,1]-shifts)
    w = np.asarray(weights)
    lo, hi = 0., 1.
    for _ in range(12):
        a = (lo+hi)/2
        derivative = fsum(w*(g-b)/((1-a)*b+a*g))+1/a-1/(1-a)
        if derivative > 0:
            lo = a
        else:
            hi = a
    return dict(alpha=(lo+hi)/2, bracket=[lo,hi], updates=12, prior='BETA_2_2',
                unique_MAP_in_bracket=True, word_reset_common_to_all_schedules=True)
