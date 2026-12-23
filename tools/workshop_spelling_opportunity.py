"""Public table capacity with the publisher's documented spelling alternatives."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from random import Random

from tools.workshop_factor_audit import FactorAudit
from tools.workshop_source_challenges import GLYPH, load_sources
from src.statistics.naibbe_table_audit import ACTIVE
from tools.workshop_table_opportunity import TABLES, stock


CHANGE = {"o": "a", "a": "o", "ch": "sh", "sh": "ch", "r": "s", "s": "r",
          "e": "ee", "ee": "e", "i": "ii", "ii": "i"}


def spellings(word, *, allow_contraction=True):
    """At most one change per emitted word, prior to any observed respacing."""
    glyphs = GLYPH.findall(word)
    forms = {word}
    for pos, sign in enumerate(glyphs):
        before = "".join(glyphs[:pos])
        if sign in CHANGE:
            forms.add(before + CHANGE[sign] + "".join(glyphs[pos + 1:]))
        if allow_contraction and sign in ("i", "e") and glyphs[pos:pos + 2] == [sign, sign]:
            forms.add(before + sign + "".join(glyphs[pos + 2:]))
    return forms


def expanded(vocabulary):
    return {form for word in vocabulary for form in spellings(word)}


def inspect_stock():
    full = stock(TABLES)
    masks = dict.fromkeys(full, 0)
    rows = []
    for index, triple in enumerate(combinations(TABLES, 3)):
        vocabulary = expanded(stock(triple))
        automaton = FactorAudit(vocabulary)
        recognized = 0
        for word in full:
            if automaton.admits(word):
                recognized += 1
                masks[word] |= 1 << index
        rows.append(dict(tables=triple, variants=len(vocabulary), admitted=recognized,
                         tested=len(full)))
    return rows, masks


def three_word_witness(masks):
    """Seek three words whose possible table triples are pairwise disjoint."""
    shortest = {}
    for word in sorted(masks, key=lambda w: (len(w), w)):
        if not masks[word]:
            raise ValueError("Every complete six-table word has a generating triple")
        shortest.setdefault(masks[word], word)
    order = sorted(shortest, key=lambda mask: (mask.bit_count(), shortest[mask]))
    # Python integers index all distinct masks that contain each table triple.
    with_triple = [sum(1 << i for i, mask in enumerate(order) if mask & (1 << j))
                   for j in range(20)]
    universe = (1 << len(order)) - 1
    disjoint = []
    for mask in order:
        candidates = universe
        for j, forbidden in enumerate(with_triple):
            if mask & (1 << j):
                candidates &= ~forbidden
        disjoint.append(candidates)
    for i, allowed in enumerate(disjoint):
        others = allowed
        while others:
            lowest = others & -others
            j = lowest.bit_length() - 1
            third = allowed & disjoint[j]
            if third:
                k = (third & -third).bit_length() - 1
                return [shortest[order[n]] for n in (i, j, k)]
            others ^= lowest
    return None


def latin_windows():
    latin, cells = load_sources()
    menu = defaultdict(set)
    for a in ACTIVE:
        menu[a].update(cells["unigram", t, a] for t in TABLES)
        for b in ACTIVE:
            menu[a+b].update(cells["prefix", t, a] + cells["suffix", s, b]
                             for t in TABLES for s in TABLES)
    rng = Random(200)
    units = []
    pos = 0
    while pos < len(latin):
        width = 1 if pos + 1 == len(latin) or rng.random() < 17 / 36 else 2
        units.append(latin[pos:pos+width])
        pos += width
    return units, menu


def latin_witness(masks, units, menu):
    """Check successive Pliny units, most frequent first, for a three-word example."""
    windows = Counter(zip(units, units[1:], units[2:]))
    # A six-table writer may choose any spelling for each known plain unit.
    for rank, (plain, repeats) in enumerate(windows.most_common(), start=1):
        a, b, c = [sorted(menu[u]) for u in plain]
        for x in a:
            for y in b:
                if masks[x] & masks[y]:
                    continue
                union = masks[x] | masks[y]
                for z in c:
                    if not union & masks[z]:
                        return dict(plain=plain, written=[x,y,z], occurrences=repeats,
                                    frequency_rank=rank, windows=len(units)-2,
                                    masks=[masks[w] for w in (x,y,z)])
    return None


def longer_witness(masks, units, menu):
    """Seek a source illustration with two impossible words for every single triple."""
    universe = (1 << 20) - 1
    for n in range(4, 13):
        for start in range(len(units)-n+1):
            plain = units[start:start+n]
            words = []
            none = at_most_one = universe
            for unit in plain:
                def remaining(word):
                    m = masks[word]
                    return ((at_most_one & m) | none).bit_count(), (none & m).bit_count(), word
                word = min(menu[unit], key=remaining)
                words.append(word)
                at_most_one = (at_most_one & masks[word]) | none
                none &= masks[word]
            if not at_most_one:
                return dict(plain=plain, written=words, unit_offset=start,
                            masks=[masks[w] for w in words])
    return None


if __name__ == "__main__":
    rows, masks = inspect_stock()
    witness = three_word_witness(masks)
    units, menu = latin_windows()
    print(json.dumps(dict(triples=rows, witness=witness, latin=latin_witness(masks, units, menu),
                          longer=longer_witness(masks, units, menu),
                          witness_masks=[masks[w] for w in witness or []]), indent=2))
