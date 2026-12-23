"""Certify what a full 78-card pack permits during retries of a fixed bigram."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
import string

SOURCE = Path("data/raw/LR007_naibbe/v2_sources/10_references__naibbe_tables.csv")
TABLES = ("alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2")
WEIGHTS = (28, 14, 11, 11, 7, 7)
LETTERS = string.ascii_lowercase
CANONICAL = "".join(c for c in LETTERS if c not in "jkw")


def main():
    with SOURCE.open(encoding="utf-8-sig") as stream:
        glyph = {row["code"]: row["glyphs"] for row in csv.DictReader(stream)}

    def render(state, table, letter):
        key = f"{state}_{TABLES[table]}_{letter}"
        return glyph.get(key, key)

    # The author checks all 26 input slots for collisions, including placeholders.
    unary = {g for code, g in glyph.items() if code.startswith("unigram_")}
    counts = Counter()
    for a, b, i, j in product(LETTERS, LETTERS, range(6), range(6)):
        counts[render("prefix", i, a) + render("suffix", j, b)] += 1

    summary = Counter()
    worst = Fraction(0)
    words = defaultdict(set)
    outside = []
    for a, b in product(CANONICAL, repeat=2):
        rejected = set()
        for i, j in product(range(6), repeat=2):
            word = render("prefix", i, a) + render("suffix", j, b)
            if word in unary or counts[word] > 1:
                rejected.add((i, j))
                words["rejected"].add(word)
            else:
                words["accepted"].add(word)
        # Any cover of the undirected rejection graph must supply at least
        # one physical card to every rejected internal pair, even a loop.
        covers = (m for m in range(64) if all(m & ((1 << i) | (1 << j)) for i, j in rejected))
        bound, mask = min((sum(w for i, w in enumerate(WEIGHTS) if m >> i & 1), m) for m in covers)
        # A card with no incident rejection edge cannot be in a rejected
        # internal pair. Two boundary cards may escape internal pairing.
        incident = {v for edge in rejected for v in edge}
        bound = min(bound, sum(WEIGHTS[i] for i in incident) // 2)
        summary[bound] += 1
        if bound >= 38:
            outside.append((a + b, bound, mask, sorted(rejected)))
        bad = sum(WEIGHTS[i] * (WEIGHTS[j] - (i == j)) for i, j in rejected)
        worst = max(worst, Fraction(bad, 78 * 77))
    ordinary = words["accepted"] | {render("unigram", i, a) for i, a in product(range(6), CANONICAL)}
    def parseable(word):
        stops = {0}
        for k in range(len(word)):
            if k in stops:
                stops.update(h for h in range(k + 1, len(word) + 1) if word[k:h] in ordinary)
        return len(word) in stops
    extra = words["rejected"] - ordinary
    print("internal-pair upper bound -> plaintext pairs", sorted(summary.items()))
    print("simple bounds insufficient", len(outside), outside[:4])
    print("max fresh-pair rejection", worst)
    print("rejected surfaces, already ordinary, additional parseable, outside ordinary syntax",
          len(words["rejected"]), len(words["rejected"] & ordinary), sum(map(parseable, extra)),
          sum(not parseable(w) for w in extra))
    assert len(outside) == 1 and outside[0][0] == "my"
    rejected = set(outside[0][3])
    pack = [x for edge, n in [((0, 3), 11), ((4, 0), 7), ((1, 0), 10),
                               ((1, 2), 4), ((5, 2), 7)] for x in edge * n]
    assert tuple(pack.count(i) for i in range(6)) == WEIGHTS
    for offset in (0, 1):
        rotated = pack[offset:] + pack[:offset]
        stream = rotated * 258
        first = (-offset) % 2
        assert all(tuple(stream[k:k+2]) in rejected for k in range(first, first+20000, 2))
    for i, j in sorted(rejected):
        word = render("prefix", i, "m") + render("suffix", j, "y")
        print(i, j, word, "ordinary" if word in ordinary else "concatenated" if parseable(word) else "outside")
    # The 10,000th pair may be at the start of a new pack following
    # previously accepted unigrams. Test all ten terminal rejected edges.
    used = (-19998) % 78
    print("cards previously used so the final retry opens a new pack", used)
    assert used == 48 and (used + 19998) % 78 == 0
    prior = (pack * 257)[used:]
    assert len(prior) == 19998
    assert all(tuple(prior[k:k+2]) in rejected for k in range(0, len(prior), 2))
    for i, j in rejected:
        final = [i, j]
        final.extend(t for t, w in enumerate(WEIGHTS) for _ in range(w - (t == i) - (t == j)))
        assert Counter(final) == Counter(pack)
    # Independently count ordered distinguishable physical cards in a
    # designated internal pair. This calculation does not use the cover.
    cards = list(enumerate(pack))
    reject_count = sum(m != n and (i, j) in rejected for m, i in cards for n, j in cards)
    assert Fraction(reject_count, 78 * 77) == Fraction(4, 13)
    assert worst == Fraction(63, 143)
    assert len(CANONICAL) == 23 and sum(summary.values()) == 529
    assert sum(n for k, n in summary.items() if k < 38) == 528
    assert min((20000 - initial) // 78 for initial in range(79)) == 255


if __name__ == "__main__":
    main()
