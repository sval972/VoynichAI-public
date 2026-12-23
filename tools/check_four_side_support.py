"""Count complete ordinary four-side opportunities. No spellings or outcomes."""
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sheet_pair_layouts import layout, scope, sections


def main():
    _, design = scope()
    section = sections()
    sides = defaultdict(set)
    for page, (_, _, sheet, _) in design.items():
        sides[sheet].add(page)
    counts = Counter()
    for view in ('IT', 'ZL'):
        for row, _ in layout(view):
            counts[view, 'local', row['side']] += len(row['usable'])
            if row['rule'] == 'strict':
                counts[view, 'strict', row['side']] += len(row['usable'])
    # Do not infer missing mates. Grant even central or uncertain sheets for
    # this upper bound. No matching by split and no reconstructed page order.
    full = []
    for pages in sides.values():
        if len(pages) != 4 or not all(re.fullmatch(r'f[0-9]+[rv]', p) for p in pages):
            continue
        if sorted(Counter(p[:-1] for p in pages).values()) != [2, 2]:
            continue
        full.append(pages)
    print('Ordinary four-side sheets', len(full))
    for rule in ('local', 'strict'):
        for minimum in (1, 44):
            supported = [pages for pages in full
                         if all(counts[w, rule, p] >= minimum
                                for w in ('IT', 'ZL') for p in pages)]
            uniform = [pages for pages in supported
                       if len({(design[p][3], section[p]) for p in pages}) == 1
                       and all(section[p] and design[p][3] for p in pages)]
            print(rule, minimum, 'all', len(supported), 'single hand/section', len(uniform))


if __name__ == '__main__':
    main()
