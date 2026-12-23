"""Re-use one completed external E2374 seed to assess between-line opportunity only."""
from collections import Counter, defaultdict
from random import Random
from tools.workshop_section_opportunity import after_omissions, switches
from tools.workshop_table_calibration import (
    checked, encode, labels_and_lengths, load_sources, plaintext_plan, preferences, prepare,
)


def shuffle_lines(book, seed):
    positions = defaultdict(list)
    for i, line in enumerate(book):
        positions[len(line)].append(i)
    result = list(book)
    rng = Random(seed)
    for indices in positions.values():
        group = [book[i] for i in indices]
        rng.shuffle(group)
        for i,row in zip(indices, group):
            result[i] = row
    return result


def run():
    groups,lengths=labels_and_lengths()
    latin,cells=load_sources()
    source_seed=23740
    plan=plaintext_plan(latin,lengths,source_seed)
    book,_=encode(plan,cells,3,source_seed+100,preferences(cells))
    banks=prepare()
    masks={}
    for row in book:
        mask=0
        for i,bank in enumerate(banks.values()):
            if checked(row,bank)!="incompatible":
                mask |= 1<<i
        if not mask:
            raise ValueError("A planted line must have a triple")
        masks[row]=mask
    rival=shuffle_lines(book,source_seed+610)
    if Counter(rival)!=Counter(book) or list(map(len,rival))!=list(lengths):
        raise ValueError("Whole line preservation failed")
    counts=Counter(masks[row].bit_count() for row in book)
    print("admissible triples per line", sorted(counts.items()))
    for name,rows in (("true",book),("shuffled",rival)):
        all_masks=[masks[r] for r in rows]
        sizes=(10,14,19,40)
        print(name,"minimum switches over 150",switches(all_masks))
        for n in sizes:
            windows=[after_omissions(all_masks[i:i+n]) for i in range(len(rows)-n+1)]
            print(n,sorted(Counter(windows).items()))


if __name__=="__main__":
    run()
