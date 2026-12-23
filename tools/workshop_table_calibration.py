"""Frozen E2374 source-only challenge. No manuscript records or external code are loaded."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
from random import Random
from time import monotonic

from tools.workshop_factor_audit import FactorAudit
from tools.workshop_source_challenges import (
    GLYPH, ROOT, TABLES, encode, load_sources, permute_positions, plaintext_plan,
)
from tools.workshop_spelling_opportunity import expanded, spellings
from tools.workshop_table_language import FactorLanguage, classify
from tools.workshop_table_opportunity import stock

GEOMETRY = ROOT / "data/metadata/workshop_line_geometry.json"
OUT = ROOT / "results/E2374"
KINDS = ("intact", "one word excused", "incompatible")


def labels_and_lengths():
    geometry = json.loads(GEOMETRY.read_bytes())
    pairs = [(g, n) for g in sorted(geometry, key=lambda k: int(k[1:])) for n in geometry[g]]
    if len(pairs) != 150 or sum(n for _, n in pairs) != 1266:
        raise ValueError("Geometry changed")
    return tuple(zip(*pairs))


def preferences(cells):
    signs = {s for word in cells.values() for s in GLYPH.findall(word)}
    return {(a, b): int.from_bytes(sha256(f"workshop external {a} {b}".encode("ascii")).digest()[:8], "big")
            for a in signs for b in signs}


def prepare():
    banks = {}
    for triple in combinations(TABLES, 3):
        vocab = expanded(stock(triple))
        banks[tuple(sorted(triple))] = (
            FactorLanguage(vocab), FactorLanguage(w[::-1] for w in vocab), FactorAudit(vocab))
    return banks


def checked(words, bank):
    forward, reverse, oracle = bank
    fast = classify(words, forward, reverse)
    exact = oracle.classify(words)
    if fast != exact:
        raise ValueError("Independent factor solvers disagree")
    return fast


def best(words, banks):
    outcome = "incompatible"
    for bank in banks.values():
        state = checked(words, bank)
        if state == "intact":
            return state
        if state == "one word excused":
            outcome = state
    return outcome


def perturb(book, seed):
    spelling, spacing, typo = [Random(seed + x) for x in (300, 400, 500)]
    for line in book:
        text = "".join(spelling.choice(sorted(spellings(w))) for w in line)
        left = spacing.randint(0, min(2, len(text)-1))
        right = spacing.randint(0, min(2, len(text)-left-1))
        text = text[left:len(text)-right]
        cuts = [0] + sorted(spacing.sample(range(1, len(text)), min(len(line), len(text))-1)) + [len(text)]
        words = [text[a:b] for a, b in zip(cuts, cuts[1:])]
        corrupt = words.copy()
        corrupt[typo.randrange(len(words))] = "?"
        yield words, corrupt


def summarize(groups, states):
    counts = {g:Counter() for g in sorted(set(groups))}
    for g, state in zip(groups, states, strict=True):
        counts[g][state] += 1
    omitted = {}
    for excluded in ("full", *counts):
        total = sum(sum(c.values()) for g,c in counts.items() if g != excluded)
        misses = sum(c["incompatible"] for g,c in counts.items() if g != excluded)
        omitted[excluded] = dict(lines=total, incompatible=misses, margin20=20*misses-total)
    affected = sum(c["incompatible"] > 0 for c in counts.values())
    decision = "unresolved"
    if affected >= 3 and all(p["margin20"] > 0 for p in omitted.values()):
        decision = "excluded"
    elif all(c["intact"] == sum(c.values()) for c in counts.values()):
        decision = "compatible"
    return dict(groups={g:{k:c[k] for k in KINDS} for g,c in counts.items()},
                omissions=omitted, affected=affected, decision=decision)


def challenge(seed, groups, lengths, plain, cells, rank, banks):
    plan = plaintext_plan(plain, lengths, seed)
    true, sections = encode(plan, cells, 3, seed+100, rank)
    six, _ = encode(plan, cells, 6, seed+100, rank)
    rearranged = permute_positions(true, seed+200)
    found = Counter()
    for i, (line, (spaced, damaged)) in enumerate(zip(true, perturb(true, seed), strict=True)):
        bank = banks[tuple(sorted(sections[i//40]))]
        for name, words, expected in (("source", line, "intact"), ("spaced", spaced, "intact"),
                                      ("damaged", damaged, "one word excused")):
            if checked(words, bank) == expected:
                found[name] += 1
    rivals = {name:summarize(groups, [best(words, banks) for words in book])
              for name,book in (("six", six), ("reassigned", rearranged))}
    return dict(seed=seed, positives=dict(found), rivals=rivals)


def save(path, data):
    part = path.with_suffix(".part")
    part.write_text(json.dumps(data, indent=2, sort_keys=True)+"\n", encoding="utf8")
    os.replace(part, path)


def main():
    groups, lengths = labels_and_lengths()
    plain, cells = load_sources()
    banks = prepare()
    rank = preferences(cells)
    OUT.mkdir(parents=True, exist_ok=True)
    version = sha256(b"".join(p.read_bytes() for p in (
        Path(__file__), ROOT/"tools/workshop_source_challenges.py", ROOT/"tools/workshop_factor_audit.py",
        ROOT/"tools/workshop_table_language.py", ROOT/"tools/workshop_spelling_opportunity.py",
        ROOT/"tools/workshop_table_opportunity.py", GEOMETRY, ROOT/"experiments/E2374_WORKSHOP_TABLE_LINES.md"))).hexdigest()
    start = monotonic()
    panels = []
    for seed in range(23740,23750):
        dest = OUT/f"calibration_{seed}.json"
        if dest.exists():
            result = json.loads(dest.read_bytes())
            if result["version"] != version or result["seed"] != seed:
                raise ValueError("Different checkpoint version")
        else:
            result = challenge(seed, groups, lengths, plain, cells, rank, banks)
            result["version"] = version
            save(dest, result)
        panels.append(result)
        print(seed, result["positives"], {name:(v["decision"],v["omissions"]["full"]["incompatible"])
                                          for name,v in result["rivals"].items()}, flush=True)
        if monotonic()-start > 720:
            raise TimeoutError("Checkpointed local CPU limit")
    passed = {arm:sum(r["rivals"][arm]["decision"]=="excluded" for r in panels) for arm in ("six","reassigned")}
    positives = all(p["positives"].get(k)==150 for p in panels for k in ("source","spaced","damaged"))
    save(OUT/"calibration.json", dict(version=version, known_positives_pass=positives, wrong_books=passed,
                                     all_pass=positives and min(passed.values())>=8))
    print(positives, passed, flush=True)


if __name__ == "__main__":
    main()
