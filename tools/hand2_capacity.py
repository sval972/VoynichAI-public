"""Check and expand released Hand 2 constructions. No other hand is read."""
import gzip
import hashlib
import itertools
import json
import re
from pathlib import Path


BASE = Path("results/E2393/r02")
MARKS = dict(K="ckh", T="cth", P="cph", F="cfh", C="ch", S="sh")


def expand(text):
    return "".join(MARKS.get(c, c) for c in text)


def load_fit(unit):
    audit = json.loads((BASE / "independent_audit.json").read_bytes())["panels"]["2_" + unit]
    blob = (BASE / f"hand2_{unit}.json.gz").read_bytes()
    assert hashlib.sha256(blob).hexdigest() == audit["compressed_certificate_sha256"]
    cert = json.loads(gzip.decompress(blob))["payload"]["certificate"]
    cover = dict(zip(cert["words"], cert["cuts"], strict=True))
    counts = dict(zip(cert["words"], cert["counts"], strict=True))
    stocks = [set(role) for role in cert["stocks"]]
    verify(stocks, cover, counts)
    assert len(counts) == 271 and sum(counts.values()) == 528
    return stocks, cover, counts


def verify(stocks, assignments, counts):
    assert len(stocks) == 3 and assignments.keys() == counts.keys()
    for w, parts in assignments.items():
        assert len(parts) == 3 and "".join(parts) == w
        assert all(p in role for p, role in zip(parts, stocks, strict=True))


def constructions():
    raw = load_fit("raw")
    comp = load_fit("compound")
    stocks = [{expand(p) for p in role} for role in comp[0]]
    choices = {expand(w): list(map(expand, parts)) for w, parts in comp[1].items()}
    assert {expand(w): n for w, n in comp[2].items()} == raw[2]
    verify(stocks, choices, raw[2])
    # Independent direction: parse each literal word, walk along literal character
    # positions using the lengths of the original atomic pieces, then slice the source.
    pattern = re.compile("ckh|cth|cph|cfh|ch|sh|[a-z]")
    encode = {v: k for k, v in MARKS.items()}
    used = [set() for _ in range(3)]
    for literal in raw[2]:
        atoms = pattern.findall(literal)
        assert "".join(atoms) == literal
        coded = "".join(encode.get(a, a) for a in atoms)
        cuts = comp[1][coded]
        i, j = len(cuts[0]), len(cuts[0]) + len(cuts[1])
        a, b = len("".join(atoms[:i])), len("".join(atoms[:j]))
        split = [literal[:a], literal[a:b], literal[b:]]
        assert split == choices[literal] and raw[2][literal] == comp[2][coded]
        for role, piece in zip(used, split, strict=True):
            role.add(piece)
    assert used == stocks and max(map(len, stocks)) == 33
    return {"literal": raw, "compound": comp, "expanded": (stocks, choices, raw[2])}


if __name__ == "__main__":
    print({k: [len(r) for r in v[0]] for k, v in constructions().items()})
