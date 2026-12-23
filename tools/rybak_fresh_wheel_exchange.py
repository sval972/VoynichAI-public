"""Exact fresh-wheel probabilities and order-three suffix exchange, source only."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re

SOURCE = Path("cache/word-wheel-source/volvelle-poc.html")
OUT = Path("results/preparation/20261128_wheel_exchange.json")


def fresh_inventory():
    raw = SOURCE.read_bytes()
    assert sha256(raw).hexdigest() == "528e6d519579c247c5e9b52f675f108ebc3384a9025578e3895ae10a0633a56a"
    code = raw.decode().split("const PRE  =", 1)[1]
    pre = [(s, int(w)) for s, w in re.findall(r"\{t:'([^']+)',w:(\d+)\}", code.split("];", 1)[0])]
    total = sum(w for _, w in pre)
    def branches(function):
        body = code.split("function " + function, 1)[1].split("\n}", 1)[0]
        return [re.findall("'([^']*)'", row) for row in re.findall(r"return \[([^\]]+)\]", body)]
    gallows = set(re.findall("'([^']*)'", code.split("const GALLOWS = new Set([")[1].split("]")[0]))
    c0, c1, c2 = branches("coresFor")
    s0, s1, s2 = branches("sufsFor")
    probabilities = Counter()
    triples = []
    for p, w in pre:
        cores = c0 if p in gallows else c1 if p in ("ch", "sh") else c2
        for c in cores:
            suffixes = s0 if c in ("ai", "o") else s1 if c in ("ee", "e", "ed") else s2
            for s in suffixes:
                surface = (p + c + s).replace("∅", "")
                probability = Fraction(w, total * len(cores) * len(suffixes))
                probabilities[surface] += probability
                triples.append([p, c, s, surface, str(probability)])
    assert sum(probabilities.values()) == 1
    return probabilities, triples


def switch(a, b):
    if len(a) != len(b) or len(a) >= 30:
        return None
    for i in range(4, len(a)):
        if a[:i] != b[:i] and a[i:] != b[i:] and a[i-3:i] == b[i-3:i]:
            return i, tuple(sorted((a[:i] + b[i:], b[:i] + a[i:])))
    return None


def rectangles(probs):
    seen = set()
    events = Counter()
    mass = Counter()
    example = {}
    for a, b in combinations(sorted(w for w in probs if w), 2):
        match = switch(a, b)
        if match is None:
            continue
        i, alternate = match
        key = tuple(sorted(((a, b), alternate)))
        if key in seen:
            continue
        seen.add(key)
        assert len({*key[0], *key[1]}) == 4
        assert switch(*alternate) == (i, (a, b))
        p, q = [probs[x] * probs[y] for x, y in key]
        group = "support" if min(p, q) == 0 else "equal" if p == q else "unequal"
        events[group] += 1
        mass[group] += 2 * (p + q)
        if group not in example:
            example[group] = [key, i, str(p), str(q)]
    return dict(events), {k: str(v) for k, v in mass.items()}, example


def synthetic_check():
    # Train on deliberately unbalanced artificial data. Multiple contexts,
    # repeated pivots, unequal suffix odds and an early stop are all possible.
    trans = defaultdict(Counter)
    for w, n in {"pabcdeu": 11, "pabcdev": 2, "qabcdeu": 1, "qabcdev": 3, "pabc": 5, "": 3}.items():
        padded = "^^^" + w + "$"
        for i in range(3, len(padded)):
            trans[padded[i-3:i]][padded[i]] += n
    def probability(word):
        result = Fraction(1)
        padded = "^^^" + word + "$"
        for i in range(3, len(padded)):
            row = trans[padded[i-3:i]]
            result *= Fraction(row[padded[i]], sum(row.values()))
        return result
    words = [a + "abcde" + b for a, b in product("pq", "uv")] + ["pabc", "qabc", ""]
    probs = Counter({word: probability(word) for word in words})
    assert sum(probs.values()) == 1
    events, mass, _ = rectangles(probs)
    assert events == {"equal": 1}
    return {w: str(p) for w, p in probs.items()}, mass


def main():
    probs, triples = fresh_inventory()
    counts, mass, examples = rectangles(probs)
    table = dict(triples=triples, surfaces={w:str(p) for w,p in sorted(probs.items())},
                 rectangles=counts, ordered_draw_mass=mass, examples=examples, synthetic=synthetic_check())
    OUT.write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")
    print(len(triples), len(probs)-1, str(probs[""]), counts, mass, examples, table["synthetic"])


if __name__ == "__main__":
    main()
