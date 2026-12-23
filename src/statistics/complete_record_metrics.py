"""Literal word/record adequacy metrics and exact page-centered correlation."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import fsum, lcm, sqrt


def page_statistics(texts, stock, alphabet, audit=False):
    counts = [0] * 10
    observed = []
    previous = None
    for text in texts:
        words = [word for word in text.split(" ") if word]
        frequency = Counter(words)
        pairs = len(words) * (len(words) - 1) // 2
        exact = sum(n * (n - 1) // 2 for n in frequency.values())
        if audit:
            distinct = 0
            for word, n in frequency.items():
                for j, char in enumerate(word):
                    for replacement in alphabet:
                        if replacement != " " and replacement != char:
                            other = word[:j] + replacement + word[j + 1:]
                            distinct += n * frequency.get(other, 0)
            assert distinct % 2 == 0
            distinct //= 2
        else:
            patterns = defaultdict(Counter)
            for word, n in frequency.items():
                for j, char in enumerate(word):
                    patterns[len(word), j, word[:j], word[j + 1:]][char] += n
            distinct = sum(
                (sum(row.values()) ** 2 - sum(n * n for n in row.values())) // 2
                for row in patterns.values()
            )
        values = (
            1, len(words), sum(word not in stock for word in words), pairs, exact, distinct,
            int(text.startswith(" ") or text.endswith(" ") or "  " in text),
            0 if previous is None else sum(previous.values()) * len(words),
            0 if previous is None else sum(n * frequency.get(word, 0) for word, n in previous.items()),
            len(text),
        )
        counts = [a + b for a, b in zip(counts, values, strict=True)]
        observed.append((len(words) + 1, len(words[0]) if words else 0))
        previous = frequency
    assert counts[0] and 0 <= counts[4] + counts[5] <= counts[3] and counts[8] <= counts[7]
    x = [pair[0] for pair in observed]
    y = [pair[1] for pair in observed]
    sufficient = [
        len(x), sum(x), sum(y), sum(value * value for value in x),
        sum(value * value for value in y), sum(a * b for a, b in observed),
    ]
    return counts, sufficient


def combine_counts(pages):
    return [sum(row[j] for row in pages) for j in range(10)]


def rates(counts):
    records, words, novel, pairs, exact, distinct, invalid, cross, adjacent, symbols = counts
    assert records and min(counts) >= 0 and novel <= words and exact + distinct <= pairs
    return (
        words / records, novel / words if words else 0.0,
        exact / pairs if pairs else 0.0, distinct / pairs if pairs else 0.0,
        invalid / records, adjacent / cross if cross else 0.0, symbols / records,
    )


def correlation(sufficient, audit=False):
    scale = lcm(*(row[0] for row in sufficient))
    covariance = vx = vy = Fraction(0) if audit else 0
    for n, sx, sy, sxx, syy, sxy in sufficient:
        assert n > 0
        if audit:
            covariance += Fraction(n * sxy - sx * sy, n)
            vx += Fraction(n * sxx - sx * sx, n)
            vy += Fraction(n * syy - sy * sy, n)
        else:
            covariance += scale * sxy - (scale // n) * sx * sy
            vx += scale * sxx - (scale // n) * sx * sx
            vy += scale * syy - (scale // n) * sy * sy
    if vx == 0 or vy == 0:
        return None
    assert vx > 0 and vy > 0
    result = float(covariance) / sqrt(float(vx) * float(vy))
    assert -1 - 1e-12 <= result <= 1 + 1e-12
    return result
