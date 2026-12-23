"""E2381 historical calibration. This entry point has no native corpus reader."""

from collections import Counter
from itertools import combinations
import json

from tools.gerard_paired_plate_intake import candidates


PICTURED = (0, 1, 2, 1, 1, 0, 1)
PANEL_SIZE = (2, 4, 1)


def assignments():
    for recto_one in combinations(range(7), 2):
        for verso in range(7):
            if verso in recto_one:
                continue
            layout = tuple(0 if i in recto_one else 2 if i == verso else 1 for i in range(7))
            if layout[1] == layout[3]:
                yield layout


def grade(donors, receivers):
    donor_sets = [set(words) for words in donors]
    counts = Counter(word for group in donor_sets for word in group)
    weights = {word: 3 - n for word, n in counts.items() if n <= 2}
    scores = [
        [sum(weights.get(w, 0) for w in words.intersection(receiver)) for receiver in receivers]
        for words in donor_sets
    ]
    totals = {layout: sum(scores[i][p] for i, p in enumerate(layout)) for layout in assignments()}
    pictured = totals[PICTURED]
    stronger = sum(t > pictured for t in totals.values())
    tied = sum(t == pictured for t in totals.values())
    by_panel = [sum(scores[i][p] for i, panel in enumerate(PICTURED) if p == panel) for p in range(3)]
    return dict(stronger=stronger, tied_including_pictured=tied, panel_scores=by_panel,
                recovered=stronger == 0 and tied == 1 and all(by_panel))


def historical_groups():
    selected = candidates(include_passages=True)
    for book in ("2", "3"):
        pages = sorted((r for r in selected if r["book"] == book and r["description"] >= 60
                        and r["remedy"] >= 84), key=lambda r: r["printed"])
        for start in range(0, len(pages) - 6, 7):
            yield book, pages[start:start + 7]


def historical_score():
    rows = []
    for book, group in historical_groups():
        donors = [r["description_words"][:60] for r in group]
        for shift in range(7):
            receivers = [[], [], []]
            for i, panel in enumerate(PICTURED):
                size = 84 // PANEL_SIZE[panel]
                receivers[panel].extend(group[(i + shift) % 7]["remedy_words"][:size])
            if list(map(len, receivers)) != [84, 84, 84]:
                raise ValueError("Incomplete historical receiver")
            rows.append(dict(book=book, pages=[r["printed"] for r in group], shift=shift,
                             **grade(donors, receivers)))
    return rows


if __name__ == "__main__":
    print(json.dumps(historical_score(), indent=2))
