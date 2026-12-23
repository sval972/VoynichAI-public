"""Causal normalized shape forecasts under stable page and local persistence."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import comb, exp, fsum, log, log1p, sqrt


def calibrate_decay(t, baseline, observed, slots):
    """Match a separate lag-three cohort while fixing the lag-one weight."""
    assert 0 <= t < 1 and 0 <= baseline < 1 and slots > 0
    raw = slots / (slots + 1) * (observed - baseline) / (1 - baseline)
    third = min(t, max(t**3, raw))
    if third == t:
        local, stable = 0., t
    elif third == t**3:
        local, stable = t, 0.
    else:
        gap = (t - third) / (1 - t)
        local = (2 * gap) / (1 + sqrt(1 + 4 * gap))
        stable = (t - local) / (1 - local)
    assert 0 <= local <= t and 0 <= stable <= t
    assert abs(local + (1 - local) * stable - t) < 1e-12
    assert abs(stable + (1 - stable) * local**3 - third) < 1e-12
    return dict(t=t, baseline=baseline, observed=observed, opportunities=slots,
                raw_lag_three=raw, lag_three=third, local=local, stable=stable,
                lag_three_residual=observed-(baseline+(1-baseline)*third))


def logsumexp(values):
    terms = tuple(values)
    peak = max(terms)
    return peak + log(fsum(exp(x - peak) for x in terms))


def convolve(left, right, audit):
    if audit:
        by_degree = [[] for _ in range(len(left) + len(right) - 1)]
        for a, u in enumerate(left):
            for b, v in enumerate(right):
                by_degree[a + b].append(u + v)
        return tuple(logsumexp(c) for c in by_degree)
    return tuple(
        logsumexp(left[j] + right[k - j]
                  for j in range(max(0, k - len(right) + 1), min(len(left), k + 1)))
        for k in range(len(left) + len(right) - 1)
    )


class StableAndLocal:
    """Dirichlet page preference with optional copying of the preceding shape."""

    def __init__(self, masses, local, stable, audit):
        self.masses = masses
        self.local = local
        self.stable = stable
        self.inv_alpha = stable / (1 - stable)
        self.audit = audit

    @lru_cache(maxsize=16000)
    def coefficients(self, shape, forced, same):
        b = self.masses[shape]
        assert b > 0 and 0 < self.local < 1 and self.stable > 0
        rising = [0.]
        for i in range(forced + same):
            rising.append(rising[-1] + log(b + i * self.inv_alpha))
        return tuple(log(comb(same, j)) + (same - j) * log(self.local) + j * log1p(-self.local)
                     + rising[forced + j] for j in range(same + 1))

    def posterior(self, shape, forced, same):
        b = self.masses[shape]
        if not self.stable or not forced:
            return b
        k = self.inv_alpha
        if not self.local:
            count = forced[shape] + same[shape]
            return (b + k * count) / (1 + k * (forced.total() + same.total()))

        n = forced.total()
        target = self.coefficients(shape, forced[shape], same[shape])
        others = (0.,)
        for z in sorted(forced):
            if z != shape:
                others = convolve(others, self.coefficients(z, forced[z], same[z]), self.audit)
        piles = convolve(others, target, self.audit)
        rising = [0.]
        for i in range(n + len(piles)):
            rising.append(rising[-1] + log1p(i * k))
        denominator = logsumexp(p - rising[n + j] for j, p in enumerate(piles))
        if self.audit:
            elevated = self.coefficients(shape, forced[shape] + 1, same[shape])
        else:
            elevated = tuple(p + log(b + (forced[shape] + j) * k) for j, p in enumerate(target))
        new_piles = convolve(others, elevated, self.audit)
        numerator = logsumexp(p - rising[n + j + 1] for j, p in enumerate(new_piles))
        return exp(numerator - denominator)

    def probability(self, shape, last, forced, same):
        preference = self.posterior(shape, forced, same)
        if last is None:
            return preference
        return self.local * int(last == shape) + (1 - self.local) * preference

    def clear(self):
        self.coefficients.cache_clear()


def binary_mass(b, stable, ones, zeros):
    """Moments of a binary page preference after seeing one anchor of its shape."""
    if not stable:
        return b**ones * (1 - b)**zeros
    k = stable / (1 - stable)
    x, y = b + k, 1 - b
    v = 1.
    for i in range(ones):
        v *= (x + i * k) / (1 + (1 + i) * k)
    for j in range(zeros):
        v *= (y + j * k) / (1 + (1 + ones + j) * k)
    return v


def anchor_path(b, local, stable, c, lag, audit):
    """Return total anchor-shape probability and residual spelling retention mass."""
    if audit:
        totals = []
        for moves in product((0, 1, 2), repeat=lag):
            state, visits = 1, 0
            for m in moves:
                if m:
                    state = m - 1
                visits += state
            if state:
                draws = sum(m != 0 for m in moves)
                probability = (
                    local**(lag - draws) * (1 - local)**draws
                    * binary_mass(b, stable, moves.count(2), moves.count(1))
                )
                totals.append((probability, probability * c**visits))
        return tuple(fsum(v[i] for v in totals) for i in range(2))

    tape = {(1, 0, 0): (1., 1.)}
    for _ in range(lag):
        received = defaultdict(lambda: [0., 0.])
        for (state, ones, zeros), (base, tilted) in tape.items():
            for target, a, z, amount in ((state, ones, zeros, local),
                                          (1, ones + 1, zeros, 1 - local),
                                          (0, ones, zeros + 1, 1 - local)):
                if amount:
                    x = received[target, a, z]
                    x[0] += amount * base
                    x[1] += amount * tilted * (c if target else 1)
        tape = received
    paired = [(binary_mass(b, stable, a, z), base, tilted)
              for (state, a, z), (base, tilted) in tape.items() if state]
    return fsum(m * p for m, p, _ in paired), fsum(m * q for m, _, q in paired)



def histories(sequence):
    forced = Counter()
    same = Counter()
    last = None
    for shape in sequence:
        (same if shape == last else forced)[shape] += 1
        last = shape
    return forced, same, last


def qualify_shape_memory():
    from fractions import Fraction as F
    from random import Random
    from time import monotonic

    B = {0: F(1, 2), 1: F(1, 3), 2: F(1, 6)}
    checks = 0
    max_delta = 0.
    for u, d in ((F(0), F(0)), (F(1, 6), F(0)), (F(0), F(1, 5)), (F(1, 5), F(1, 4))):
        t = u + (1 - u) * d
        target = d + (1 - d) * u**3
        fit = calibrate_decay(float(t), .16, .16 + .84 * float(target) * 1001 / 1000, 1000)
        assert abs(fit["local"] - float(u)) < 2e-12 and abs(fit["stable"] - float(d)) < 2e-12
        engines = [StableAndLocal({k: float(v) for k, v in B.items()}, float(u), float(d), a)
                   for a in (False, True)]

        @lru_cache(maxsize=500)
        def actual(sequence):
            if not sequence:
                return F(1)
            terms = []
            alpha = (1 - d) / d if d else None
            for latent in product((False, True), repeat=len(sequence)-1):
                p = B[sequence[0]]
                counts = Counter({sequence[0]: 1})
                for past, now, copied in zip(sequence, sequence[1:], latent):
                    if copied:
                        p *= u * int(past == now)
                    else:
                        draw = ((alpha * B[now] + counts[now]) / (alpha + counts.total())
                                if d else B[now])
                        p *= (1 - u) * draw
                        counts[now] += 1
                terms.append(p)
            return sum(terms)

        for n in range(5):
            for prefix in product(B, repeat=n):
                forced, same, last = histories(prefix)
                denominator = actual(prefix)
                for engine in engines:
                    p = [engine.probability(z, last, forced, same) for z in B]
                    assert abs(fsum(p) - 1) < 1e-12
                    for k, z in enumerate(B):
                        delta = abs(p[k] - float(actual((*prefix, z)) / denominator))
                        assert delta < 1e-12
                        max_delta = max(max_delta, delta)
                        checks += 1
        for engine in engines:
            engine.clear()
        for b, c, lag in product((.02, .14, .55, .8), (0., .08, .5, .93), (1, 3, 5)):
            vals = anchor_path(b, float(u), float(d), c, lag, False)
            alternate = anchor_path(b, float(u), float(d), c, lag, True)
            assert max(abs(x - y) for x, y in zip(vals, alternate, strict=True)) < 1e-12
            envelope = float(d + (1 - d) * u**lag)
            assert abs(vals[0] - (b + (1 - b) * envelope)) < 1e-12
            if lag == 1:
                assert abs(vals[1] - c * vals[0]) < 1e-12
            checks += 1

    rng = Random(2165)
    words = []
    for _ in range(18):
        length = 102
        tape = [rng.randrange(16)]
        for _ in range(length - 1):
            tape.append(tape[-1] if rng.random() < .24 else rng.randrange(16))
        words.append(tape)
    timings = []
    outputs = []
    for audit in (False, True):
        engine = StableAndLocal({j: 1/16 for j in range(16)}, .22, .16, audit)
        started = monotonic()
        scored = []
        for tape in words:
            forced, same = Counter(), Counter()
            last = None
            for shape in tape:
                scored.append(engine.probability(shape, last, forced, same))
                (same if shape == last else forced)[shape] += 1
                last = shape
        timings.append(monotonic() - started)
        outputs.append(scored)
        engine.clear()
    delta = max(abs(x-y) for x,y in zip(*outputs, strict=True))
    assert delta < 1e-12
    return dict(status="CORE_PASS", invented_only=True, finite_checks=checks,
                finite_max_abs_delta=max_delta, benchmark_count=len(outputs[0]),
                benchmark_max_abs_delta=delta, producer_seconds=timings[0], audit_seconds=timings[1])


if __name__ == "__main__":
    import json
    print(json.dumps(qualify_shape_memory()))
