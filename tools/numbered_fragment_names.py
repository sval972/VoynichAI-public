"""E2382 known-answer test of English one-word plant captions."""

import json
import re

from tools.gerard_paired_plate_intake import candidates


def historical_scores():
    chapters = [row for row in candidates(include_passages=True) if row["book"] == "2"]
    scores = []
    for row in chapters:
        ending = re.search(r"[.:]\s*([A-Za-z]+)\.\s*$", row["figure"])
        if not ending:
            continue
        word = ending[1].lower()
        other = sorted((r for r in chapters if r is not row),
                       key=lambda r: (abs(r["printed"] - row["printed"]), r["printed"]))
        panel = [row, *other[:15]]
        found = [r["printed"] for r in panel if word in r["description_words"][:44]]
        own = row["printed"]
        scores.append(dict(page=own, caption=word, candidates=[r["printed"] for r in panel],
                           matches=found, correct=found == [own],
                           wrong_unique=len(found) == 1 and own not in found,
                           nearest_wrong=found == [other[0]["printed"]]))
    return scores


if __name__ == "__main__":
    print(json.dumps(historical_scores(), indent=2))
