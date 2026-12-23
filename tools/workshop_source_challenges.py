"""Build paired known-key workshop examples from public Latin and the printed table.

There is no manuscript input. Independent random streams share the plaintext and
reuse events across table restrictions. The boundary preference is supplied by
the caller; the external author's whole-manuscript fit is never needed.
"""
from collections import defaultdict
from hashlib import sha256
from random import Random
import re

from src.statistics.naibbe_table_audit import ACTIVE, STATES, TABLES, parse_table
from tools.workshop_table_opportunity import HASH, PATH, ROOT


PLINY = ROOT / "literature/raw/MARGIN_COLUMN/workshop_pliny_norm.txt"
PLINY_HASH = "aebbccc2e0b7d19fda6d231bb61d45ade813e029f20d5fc6a6f04699391ae4d9"
WEIGHTS = (28, 14, 11, 11, 7, 7)
GLYPH = re.compile(r"c[ktpf]h|ch|sh|.")


def load_sources():
    latin, table = PLINY.read_bytes(), PATH.read_bytes()
    if sha256(latin).hexdigest() != PLINY_HASH or sha256(table).hexdigest() != HASH:
        raise ValueError("Public input version changed")
    plain = "".join(re.findall("[a-z]+", latin.decode("utf-8").lower()))
    plain = plain.replace("w", "uu").replace("j", "i").replace("k", "c")
    cells = {tuple(row["code"].split("_")): row["glyphs"] for row in parse_table(table)}
    if set(plain) - set(ACTIVE) or any(
        (role, table, letter) not in cells
        for role in STATES for table in TABLES for letter in ACTIVE
    ):
        raise ValueError("Plaintext alphabet or cell coverage changed")
    return plain, cells


def plaintext_plan(plain, lengths, seed):
    """A fresh passage offset and a fixed consumption/reuse schedule for both arms."""
    units_rng = Random(2 * seed)
    reuse_rng = Random(2 * seed + 1)
    # No wraparound or repeated passage within a book.
    needed = 2 * sum(lengths)
    if not lengths or min(lengths) < 1 or needed > len(plain):
        raise ValueError("Invalid book dimensions")
    cursor = units_rng.randrange(len(plain) - needed + 1)
    lines = []
    for length in lengths:
        line = []
        for _ in range(length):
            if line and reuse_rng.random() < 0.22:
                unit = reuse_rng.choice(line)
            else:
                width = 1 if units_rng.random() < 17 / 36 else 2
                unit = plain[cursor:cursor + width]
                cursor += width
            line.append(unit)
        lines.append(tuple(line))
    return lines


def encode(plan, cells, width, seed, preferences):
    """One triple or all six per block; each line has a fresh boundary state."""
    if width not in (3, 6):
        raise ValueError("Expected three or six tables")
    section_rng, cell_rng = Random(2 * seed), Random(2 * seed + 1)
    sections, output = [], []
    for line_number, units in enumerate(plan):
        if line_number % 40 == 0:
            section = sorted(section_rng.sample(range(len(TABLES)), width))
            tables = [TABLES[i] for i in section]
            weights = [WEIGHTS[i] for i in section]
            sections.append(tuple(tables))

        def cell(role, letter):
            table = cell_rng.choices(tables, weights)[0]
            return cells[role, table, letter]

        def render(unit):
            def draw():
                if len(unit) == 1:
                    return cell("unigram", unit)
                return cell("prefix", unit[0]) + cell("suffix", unit[1])
            candidates = [draw() for _ in range(3)]
            if last is None:
                return candidates[0]
            return max(candidates, key=lambda word: preferences.get(
                (last, GLYPH.match(word)[0]), 0.5))

        last, words = None, []
        for unit in units:
            word = render(unit)
            if words and word == words[-1]:
                word = render(unit)
            last = GLYPH.findall(word)[-1]
            words.append(word)
        output.append(tuple(words))
    return output, sections


def permute_positions(book, seed):
    """Exchange words across lines within first, middle and last position strata."""
    rng = Random(seed)
    result = [list(line) for line in book]
    slots = defaultdict(list)
    for i, line in enumerate(book):
        for j in range(len(line)):
            role = "first" if j == 0 else "last" if j == len(line) - 1 else "middle"
            slots[role].append((i, j))
    for positions in slots.values():
        words = [book[i][j] for i, j in positions]
        rng.shuffle(words)
        for (i, j), word in zip(positions, words):
            result[i][j] = word
    return list(map(tuple, result))
