"""Finite invented catalogues only. No document, URLs, file reads or inputs."""
from itertools import product
from fractions import Fraction as F


def main():
    # work, earliest, latest, explicit feature (None if unknown)
    works = (("early-inaccessible", 1, 2, None),
             ("model", 4, 6, True),
             ("second", 5, 7, True),
             ("ordinary", 5, 7, False),
             ("silent", 7, 8, None),
             ("later-copy", 9, 10, True))
    # The later copy is known to depend on the model. An undated copy
    # cannot enter the finite interval calculation. A duplicate index
    # entry adds no work. The repaint is its own later event.
    labels = [r[0] for r in works] + ["model", "undated-copy"]
    assert len(labels) == 8 and len(set(labels)) == 7
    dated = [r for r in works if r[3] is True]
    assert len({("model" if n == "later-copy" else n) for n, *_ in dated}) == 2
    first, last, all_first, all_last, prevalence = (set() for _ in range(5))
    for dates in product(*(range(a, b + 1) for _, a, b, _ in works)):
        visible = [t for t, r in zip(dates, works) if r[3] is True]
        first.add(min(visible))
        last.add(max(visible))
        for hidden in product([False, True], repeat=2):
            possible = visible + [dates[i] for i, yes in zip((0, 4), hidden) if yes]
            all_first.add(min(possible))
            all_last.add(max(possible))
            prevalence.add(F(len(possible), len(works)))
    assert (min(first), max(first)) == tuple(min(r[j] for r in dated) for j in (1, 2))
    assert (min(last), max(last)) == tuple(max(r[j] for r in dated) for j in (1, 2))
    assert first == {4, 5, 6} and last == {9, 10}
    assert all_first == {1, 2, 4, 5, 6} and all_last == last
    assert prevalence == {F(3, 6), F(4, 6), F(5, 6)}
    # Independent uniform choices are NOT assumed, only feasibility.
    assert {a < b for a in range(4, 7) for b in range(5, 8)} == {True, False}
    assert {b < a for a in range(4, 7) for b in range(5, 8)} == {True, False}
    # The core precedes inventory. A repaint may follow even without copying.
    assert all(core <= 6 < repaint for core in range(4, 7) for repaint in (11, 12))
    print("Invented only. Known dates of first occurrence 4..6, last 9..10.")
    print("Allowing missing descriptions adds 1 and 2, not 3. Possible counts 3..5 of 6.")


if __name__ == "__main__":
    main()
