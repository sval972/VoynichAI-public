"""Source-only feasibility for the Book III column order. No native word input."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import re

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "results/E2373/strasbourg_1613_row_lookup.tsv"
GEOMETRY = ROOT / "data/metadata/workshop_line_geometry.json"
LATIN = ROOT / "literature/raw/MARGIN_COLUMN/workshop_pliny_norm.txt"
OUT = ROOT / "results/E2373/sequential_source_feasibility.json"


def anonymous(words):
    codes = {}
    return tuple(codes.setdefault(w, len(codes)) for w in words)


def groups(pattern):
    positions = defaultdict(list)
    for i, symbol in enumerate(pattern):
        positions[symbol].append(i)
    return tuple(tuple(indices) for indices in positions.values())


def injective(domains):
    # An identity with at least n choices can be assigned after the other
    # identities: at most n-1 of its carriers will then be occupied.
    small = sorted((d for d in domains if d.bit_count() < len(domains)), key=int.bit_count)
    owners = {}

    def augment(i, visited):
        remaining = small[i]
        while remaining:
            word = remaining & -remaining
            remaining ^= word
            if word in visited:
                continue
            visited.add(word)
            if word not in owners or augment(owners[word], visited):
                owners[word] = i
                return True
        return False

    return all(augment(i, set()) for i in range(len(small)))


def possible(columns, offsets, start):
    domains = []
    for positions in offsets:
        common = columns[(start + positions[0]) % len(columns)]
        for offset in positions[1:]:
            common &= columns[(start + offset) % len(columns)]
        if not common:
            return False
        domains.append(common)
    return injective(domains)


def sources():
    for path, digest in [(LEDGER, "e960d2d335cd0792b30e5f0d9a87364fe2b76e7e979cf6da5967f8f54e343d16"),
                         (GEOMETRY, "0659045427cea6e61c6e9bc05b4c761c45b39b6731126332497e58f67b2cf128"),
                         (LATIN, "aebbccc2e0b7d19fda6d231bb61d45ade813e029f20d5fc6a6f04699391ae4d9")]:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with LEDGER.open(encoding="utf8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    columns = [defaultdict(list) for _ in range(132)]
    uncertain = set()
    for row in rows:
        c = (int(row["scan"])-465)*3 + int(row["column"])-1
        if row["uncertainty"]:
            uncertain.add(c)
        else:
            columns[c][row["printed_selector"].lower().replace("v","u")].append(row["collation_reading"])
    words = sorted({word for col in columns for forms in col.values() for word in forms})
    index = {w: 1 << i for i, w in enumerate(words)}
    confirmed = [sum({index[w] for values in col.values() for w in values}) for col in columns]
    # At most one position visits each column on these short lines. One
    # unresolved cell can supply any carrier there. Allow a private novel
    # word for every identity as well as all the confirmed carrier spellings.
    universe = (1 << (len(words) + 132))-1
    generous = [universe if c in uncertain else d for c, d in enumerate(confirmed)]
    swapped = generous.copy()
    swapped[36], swapped[37] = swapped[37], swapped[36]  # scan 477, headings 2,2,3
    lengths = [n for panel in json.loads(GEOMETRY.read_bytes()).values() for n in panel]
    plain = "".join(re.findall("[a-z]", LATIN.read_text("utf8").lower())).replace("v","u").replace("j","i")
    assert set(plain) <= set("abcdefghiklmnopqrstuxyzw")
    return columns, (confirmed, generous, swapped), uncertain, lengths, plain


def small_oracle():
    # All nonempty subsets of a three-word stock in each of three columns,
    # plus an unrestricted cell setting represented by that full stock.
    tests = 0
    for col in product(range(1,8), repeat=3):
        for n in (1,2,3):
            patterns = {anonymous(p) for p in product(range(3), repeat=n)}
            for start in range(3):
                options = [[v for v in range(3) if col[(start+i)%3] & (1<<v)] for i in range(n)]
                oracle = {anonymous(p) for p in product(*options)}
                for p in patterns:
                    assert possible(col, groups(p), start) == (p in oracle)
                    tests += 1
    return tests


def main():
    cells, stocks, uncertain, lengths, plain = sources()
    oracle_tests = small_oracle()

    @lru_cache(None)
    def starts(p, mode):
        assert len(p) <= 132
        indices = groups(p)
        return frozenset(s for s in range(132) if possible(stocks[mode], indices, s))

    def verdict(p):
        if starts(p, 0):
            return "confirmed fit"
        if starts(p, 1):
            return "uncertainty-only fit"
        if starts(p, 2):
            return "heading-swap-only fit"
        return "impossible"

    # Independent real-table check. Construct membership from literal word
    # strings, then use Hall's subset criterion, independent of augmenting paths.
    strings = [set(w for vs in col.values() for w in vs) for col in cells]

    def verify(p):
        for mode in range(3):
            for s in range(132):
                choices = []
                for offsets in groups(p):
                    ids = [(s+i)%132 for i in offsets]
                    if mode == 2:
                        ids = [37 if c == 36 else 36 if c == 37 else c for c in ids]
                    active = [c for c in ids if not mode or c not in uncertain]
                    if active:
                        d = set.intersection(*(strings[c] for c in active))
                        if len(d) < len(set(p)):
                            choices.append(d)
                fits = all(len(set.union(*subset)) >= size
                           for size in range(1,len(choices)+1)
                           for subset in combinations(choices,size))
                assert fits == (s in starts(p, mode))

    examples = {}
    stress = {}
    for n in (4,8,13):
        for name, size in (("one pair",2), ("one triple",3), ("two pairs",4), ("one quadruple",4)):
            tally = Counter()
            for positions in combinations(range(n), size):
                partitions = [(positions,)]
                if name == "two pairs":
                    partitions = [((positions[0], j), tuple(x for x in positions[1:] if x!=j))
                                  for j in positions[1:]]
                for parts in partitions:
                    z = list(range(n))
                    for part in parts:
                        for i in part:
                            z[i] = part[0]
                    p = anonymous(z)
                    result = verdict(p)
                    tally[result] += 1
                    examples.setdefault((n,name,result),p)
            stress[f"{n} tokens, {name}"] = tally
    for p in set(examples.values()):
        verify(p)

    origins = defaultdict(list)
    for c,col in enumerate(cells):
        for letter, values in col.items():
            origins[letter].append(c)
    tallies = defaultdict(Counter)
    repeats = defaultdict(Counter)
    sampled_patterns = set()
    by_book = []
    for book in range(100):
        rng = Random(237300 + book)
        book_bad = Counter()
        for n in lengths:
            # A literal, known positive: every selected 1613 cell must be
            # readable with the required printed label. Never repair the key.
            while True:
                s = rng.randrange(132)
                k = rng.randrange(len(plain)-n+1)
                message = plain[k:k+n]
                if all(letter in cells[(s+i)%132] for i,letter in enumerate(message)):
                    break
            sequential = [rng.choice(cells[(s+i)%132][letter]) for i,letter in enumerate(message)]
            random_cols = [rng.choice(cells[rng.choice(origins[letter])][letter]) for letter in message]
            shuffled = sequential.copy()
            rng.shuffle(shuffled)
            assert s in starts(anonymous(sequential),0)
            for name, tokens in (("sequential", sequential), ("random column", random_cols),
                                 ("permuted sequential", shuffled)):
                p = anonymous(tokens)
                sampled_patterns.add(p)
                result = verdict(p)
                tallies[name][result] += 1
                repeats[name][len(tokens)-len(set(tokens))] += 1
                book_bad[name] += int(result=="impossible")
        by_book.append(dict(book_bad))
    # Recheck actual sampled pattern memberships with the second method.
    for p in sampled_patterns:
        verify(p)
    # Trace a real source-positive repeat crossing the wrap boundary.
    wrap = []
    for s in range(120,132):
        for d in range(1,13):
            t=(s+d)%132
            shared=sorted(strings[s]&strings[t])
            if t<s and shared:
                wrap.append([s+1,t+1,d,shared[0]])
    # Force the observed wrap overlap into every sufficiently long line.
    # Enumerate the positions of its single pair under uniform shuffling.
    pair_positions = {}
    for n in sorted(set(lengths)):
        if n < 8:
            continue
        line = []
        used = {"pasa"}
        for pos in range(n):
            stock = strings[(129 + pos) % 132]
            word = "pasa" if pos in (0, 7) else min(stock - used)
            assert word in stock
            line.append(word)
            used.add(word)
        assert 129 in starts(anonymous(line), 0)
        placements = Counter()
        for a, b in combinations(range(n), 2):
            identities = list(range(n))
            identities[b] = identities[a]
            placements[verdict(anonymous(identities))] += 1
        pair_positions[n] = dict(source_positive=line, shuffled_placements=placements)
    result = dict(oracle_start_patterns=oracle_tests, historical_columns=132,
                  uncertain_columns_1based=sorted(c+1 for c in uncertain),
                  lengths=dict(sorted(Counter(lengths).items())), control_lines=tallies,
                  repeat_excess=repeats, impossible_by_book=by_book,
                  stress=stress, example_patterns={" / ".join(map(str,k)):v for k,v in examples.items()},
                  wrap_overlap=wrap, planted_overlap_by_length=pair_positions,
                  independently_checked_patterns=len(set(examples.values()) | sampled_patterns))
    OUT.write_bytes((json.dumps(result,indent=2)+"\n").encode())
    print(json.dumps({k:result[k] for k in ("control_lines","repeat_excess","wrap_overlap","stress")}))


if __name__ == "__main__":
    main()
