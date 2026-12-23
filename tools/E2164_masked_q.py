"""Exact wildcard sums for the grouped E2090 spelling marginal.

Spelling support, group transitions, length and fitting membership come from
the original shared law. A hole changes one typed codepoint and preserves
length, the initial q flag and the terminal y flag.
"""
from collections import defaultdict
from functools import lru_cache
from math import fsum


def shape(word):
    return len(word), word.startswith("q"), word.endswith("y")


def mask(word, site):
    return shape(word), site, word[:site], word[site + 1:]


def compatible(word, site, sign):
    return (
        (site != 0 or (sign == "q") == word.startswith("q"))
        and (site != len(word) - 1 or (sign == "y") == word.endswith("y"))
    )


class MaskedAtomicMass:
    """Sum all grouped paths with a single compatible wildcard per output."""

    def __init__(self, fragments):
        self.fragments = tuple(fragments)
        self.exact_prefix = defaultdict(list)
        self.fragments_with_hole = defaultdict(list)
        self.max_width = max(map(len, self.fragments))
        for atom, fragment in enumerate(fragments):
            self.exact_prefix[fragment[0]].append((atom, fragment))
            for offset, sign in enumerate(fragment):
                key = fragment[:offset], fragment[offset + 1:]
                self.fragments_with_hole[key].append((atom, sign))

    def matching(self, word):
        return [
            [(atom, offset + len(fragment)) for atom, fragment in self.exact_prefix.get(word[offset], ())
             if word.startswith(fragment, offset)]
            for offset in range(len(word))
        ]

    def crossings(self, word, site):
        """Enumerate the unique atom boundary pair straddling a typed position."""
        n = len(word)
        for begin in range(max(0, site - self.max_width + 1), site + 1):
            for end in range(site + 1, min(n, begin + self.max_width) + 1):
                key = word[begin:site], word[site + 1:end]
                choices = self.fragments_with_hole.get(key, ())
                for atom, sign in choices:
                    if compatible(word, site, sign):
                        yield begin, atom, end

    def forward(self, start, transition, matching):
        """Literal prefix masses indexed by the previous two atoms."""
        n = len(matching)
        stop = len(start)
        reached = [defaultdict(float) for _ in range(n + 1)]
        for atom, dest in matching[0]:
            reached[dest][stop, atom] += start[atom]
        for i in range(1, n):
            for (older, previous), prefix in reached[i].items():
                for atom, dest in matching[i]:
                    reached[dest][previous, atom] += prefix * transition[older, previous, atom]
        return reached

    def holes(self, word, start, transition, audit):
        assert word
        n = len(word)
        stop = len(start)
        exact = self.matching(word)
        if audit:
            # Recompute the full lattice with each hole. Outside atoms remain exact.
            rates = []
            for site in range(n):
                mixed = [[edge for edge in row if edge[1] <= site or i > site]
                         for i, row in enumerate(exact)]
                for begin, atom, end in self.crossings(word, site):
                    mixed[begin].append((atom, end))
                end = self.forward(start, transition, mixed)[n]
                rates.append(fsum(p * transition[a, b, stop] for (a, b), p in end.items()))
            return tuple(rates)

        reached = self.forward(start, transition, exact)

        @lru_cache(maxsize=None)
        def suffix(pos, a, b):
            if pos == n:
                return transition[a, b, stop]
            return fsum(transition[a, b, x] * suffix(dest, b, x) for x, dest in exact[pos])

        result = []
        for site in range(n):
            terms = []
            for begin, atom, end in self.crossings(word, site):
                if begin == 0:
                    terms.append(start[atom] * suffix(end, stop, atom))
                else:
                    terms.extend(p * transition[a, b, atom] * suffix(end, b, atom)
                                 for (a, b), p in reached[begin].items())
            result.append(fsum(terms))
        return tuple(result)


def membership_scales(width, atom_width, grouped_known, shared_known):
    assert width > 0 and atom_width > 0
    original = width / atom_width
    if grouped_known == 0:
        assert shared_known == 0
        return 0., original
    if grouped_known == 1:
        assert shared_known == 1
        return original, 0.
    assert 0 < grouped_known < 1 and 0 < shared_known < 1
    return original * shared_known / grouped_known, original * (1 - shared_known) / (1 - grouped_known)


def corrected_mass(raw, known_mass, known_scale, novel_scale):
    if not known_mass:
        return raw * novel_scale
    assert known_scale > 0
    return fsum((raw * novel_scale, known_mass * (1 - novel_scale / known_scale)))


def conditional_redraw(word_mass, holes):
    n = len(holes)
    assert n and word_mass > 0 and all(total + 1e-14 * word_mass >= word_mass for total in holes)
    exact = fsum(word_mass / total for total in holes) / n
    alternatives = fsum(max(0., total - word_mass) for total in holes)
    return min(1., exact), alternatives



def qualify_masked_mass():
    """Check distinct implementations and an enumerated held-out-sign sum."""
    from itertools import product
    from random import Random
    from time import monotonic
    import numpy as np

    alphabet = "abqy"
    fragments = tuple(alphabet) + ("ab", "ab", "aby", "qy", "ay", "qa", "bq")
    stop = len(fragments)
    random = np.random.default_rng(2164)
    start = random.uniform(.05, 1., size=stop)
    start /= start.sum()
    transition = random.uniform(.02, 1., size=(stop + 1, stop + 1, stop + 1))
    transition /= transition.sum(axis=-1, keepdims=True)
    engine = MaskedAtomicMass(fragments)

    @lru_cache(maxsize=1000)
    def enumerated(word):
        def run(at, history):
            if at == len(word):
                return transition[history[-2], history[-1], stop]
            total = []
            for i, fragment in enumerate(fragments):
                if word.startswith(fragment, at):
                    p = start[i] if not at else transition[history[-2], history[-1], i]
                    path = (stop, i) if not at else (*history, i)
                    total.append(p * run(at + len(fragment), path))
            return fsum(total)
        return run(0, ())

    maximum = checks = 0
    for n in range(1, 5):
        for signs in product(alphabet, repeat=n):
            w = "".join(signs)
            a, b = (engine.holes(w, start, transition, audit) for audit in (False, True))
            exact = enumerated(w)
            terms = [[enumerated(w[:i] + sign + w[i + 1:])
                      for sign in alphabet if compatible(w, i, sign)] for i in range(n)]
            wanted = tuple(fsum(row) for row in terms)
            for x, y, z in zip(a, b, wanted, strict=True):
                error = max(abs(x - z), abs(y - z)) / z
                assert error <= 2e-14
                maximum = max(maximum, error)
                checks += 1
            mass, variants = conditional_redraw(exact, a)
            expected_mass = fsum(exact / total for total in wanted) / n
            assert abs(mass - expected_mass) <= 1e-14
            assert abs(variants - sum(sum(row) - exact for row in terms)) <= 1e-14

    raw = .047 + .023
    scale = membership_scales(.1, .23, .5, .85)
    corrected = corrected_mass(raw, .047 * scale[0], *scale)
    assert abs(corrected - (.047 * scale[0] + .023 * scale[1])) <= 1e-14
    assert membership_scales(.12, .4, 1, 1) == (.3, 0.)
    assert membership_scales(.12, .4, 0, 0) == (0., .3)

    large_alphabet = "abcdefghijklmnopqsty"
    keys = tuple(large_alphabet) + ("ch", "sh", "ck", "ct", "ph", "th", "ed", "ee",
                                   "eey", "in", "aiin", "ol", "or", "am", "ch", "sh")
    stop = len(keys)
    start = random.uniform(.05, 1., size=stop)
    start /= start.sum()
    transition = random.uniform(.02, 1., size=(stop + 1, stop + 1, stop + 1))
    transition /= transition.sum(axis=-1, keepdims=True)
    engine = MaskedAtomicMass(keys)
    rng = Random(2164)
    words = sorted({"".join(rng.choices(large_alphabet, k=rng.randrange(4, 16))) for _ in range(1500)})
    start_time = monotonic()
    a = [engine.holes(w, start, transition, False) for w in words]
    producer = monotonic() - start_time
    start_time = monotonic()
    b = [engine.holes(w, start, transition, True) for w in words]
    auditor = monotonic() - start_time
    ratios = [abs(x - y) / max(x, y) for left, right in zip(a, b, strict=True)
              for x, y in zip(left, right, strict=True)]
    assert ratios and max(ratios) <= 2e-14
    return dict(owned_only=True, enumerated_sites=checks, max_relative_error=maximum,
                benchmark_words=len(words), benchmark_sites=len(ratios),
                benchmark_max_relative_error=max(ratios), producer_seconds=producer,
                auditor_seconds=auditor)


if __name__ == "__main__":
    import json
    print(json.dumps(qualify_masked_mass()))
