"""Known-answer comparison of contiguous letter streams and word-edge shorthand."""
from collections import Counter
from itertools import pairwise
from math import fsum, log2

SIZE = 1024
MODES = ("FULL", "INITIAL", "FINAL")


def tapes(words):
    assert len(words) == SIZE and all(words)
    full = "".join(words)
    start = (len(full) - SIZE) // 2
    return {"FULL": full[start:start+SIZE], "INITIAL": "".join(w[0] for w in words),
            "FINAL": "".join(w[-1] for w in words)}


def gain(train, held, width, audit):
    singles = Counter(train)
    edges = Counter(pairwise(train))
    prefixes = Counter(train[:-1])
    strength = 8
    def ratio(a, b):
        base = (singles[b] + .5) / (len(train) + width / 2)
        return (edges[a, b] / base + strength) / (prefixes[a] + strength)
    if audit:
        held_pairs = Counter(pairwise(held))
        bits = []
        for (a, b), freq in sorted(held_pairs.items()):
            base = (2 * singles[b] + 1) / (2 * len(train) + width)
            predicted = (edges[a, b] + strength * base) / (prefixes[a] + strength)
            bits.append(freq * (log2(predicted) - log2(base)))
        return fsum(bits) / (len(held) - 1)
    return fsum(log2(ratio(a, b)) for a, b in pairwise(held)) / (len(held) - 1)


def score(tape, audit):
    middle = len(tape) // 2
    width = len(set(tape))
    left, right = tape[:middle], tape[middle:]
    return round((gain(left, right, width, audit) + gain(right, left, width, audit)) / 2, 10)


def sample(words, audit):
    n = min(8, len(words) // SIZE)
    assert n >= 2
    starts = [i * (len(words) - SIZE) // (n - 1) for i in range(n)]
    assert all(b >= a + SIZE for a, b in pairwise(starts))
    chunks = []
    for start in starts:
        streams = tapes(words[start:start + SIZE])
        chunks.append(dict(start=start, end=start+SIZE, scores={m:score(t, audit) for m,t in streams.items()},
                           alphabets={m:len(set(t)) for m,t in streams.items()}))
    return chunks


def assess(by_source, fitting, challenge):
    assert set(by_source) == set(fitting) | set(challenge) and not set(fitting) & set(challenge)
    fits = [c["scores"] for s in fitting for c in by_source[s]]
    lo = min(c["FULL"] for c in fits)
    hi = max(c[m] for c in fits for m in ("INITIAL","FINAL"))
    threshold = (lo + hi) / 2
    rows = {}
    for source, chunks in by_source.items():
        correct = {m:sum((c["scores"][m] > threshold if m=="FULL" else c["scores"][m] < threshold)
                         for c in chunks) for m in MODES}
        margins = [c["scores"]["FULL"] - max(c["scores"]["INITIAL"],c["scores"]["FINAL"]) for c in chunks]
        rows[source] = dict(chunks=len(chunks), correct=correct, margin_range=[min(margins),max(margins)],
                            ranges={m:[min(c["scores"][m] for c in chunks),max(c["scores"][m] for c in chunks)] for m in MODES})
    passed = lo - hi > .05 and all(r["chunks"] >= 6 and min(r["correct"].values()) == r["chunks"] and
                                  r["margin_range"][0] > .05 for r in rows.values())
    return dict(fit_full_min=lo, fit_edge_max=hi, threshold=threshold, sources=rows, qualified=passed)
