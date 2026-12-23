"""A generated glyph-class control and a diplomatic Latin exercise. No native input."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
from tools.fontenay_pair_text import charters

# Input names specify chart shapes, not an inverse mapping from sounds.
# For scoring a p-p run only, preserve actual letters, boundaries, and missingness.
# ALT is damaged/plain-or-framed ink. BOUND is certain space/punctuation.
SHAPES = {'P':('p',), 'FRAME':('epe',), 'O':('o','a'),
          'ALT':('p','epe'), 'BOUND':('|',), 'UNK':None}


def verdict(sequence):
    if any(SHAPES.get(s) is None for s in sequence):
        return 'unknown'
    hits = {'pp' in ''.join(parts) for parts in product(*(SHAPES[s] for s in sequence))}
    return {frozenset((True,)):'forced',frozenset((False,)):'absent',
            frozenset((True,False)):'ambiguous'}[frozenset(hits)]


def independent(sequence):
    # Finite automaton. Combine local transitions without building complete strings.
    if any(s not in SHAPES or SHAPES[s] is None for s in sequence):
        return 'unknown'
    states = {(False,False)}
    for s in sequence:
        following = set()
        for last,hit in states:
            for value in SHAPES[s]:
                prior,found = last,hit
                for c in value:
                    found |= prior and c=='p'
                    prior = c=='p'
                following.add((prior,found))
        states = following
    found = {hit for _,hit in states}
    return 'ambiguous' if len(found)==2 else 'forced' if found=={True} else 'absent'


def main():
    fixtures = [('O P P O','forced'),('O P O','absent'),('FRAME FRAME','absent'),
                ('P ALT','ambiguous'),('P BOUND P','absent'),('P UNK P','unknown'),
                ('P UNDEFINED P','unknown')]
    for sequence,expected in fixtures:
        assert verdict(sequence.split()) == expected
    checked = 0
    for n in range(1,5):
        for seq in product(SHAPES,repeat=n):
            assert independent(seq)==verdict(seq)
            checked += 1
    counts = Counter()
    types = {'double':set(),'other':set()}
    docs = {'double':set(),'other':set()}
    for page,(rows,_) in charters().items():
        for _,short,long,tag in rows:
            if tag or short!=long or 'p' not in short:
                continue
            # Inspect adjacent complete units, never omit an intervening unit.
            flag = 'double' if ('p','p') in zip(short,short[1:]) else 'other'
            # Synthetic projection onto the fixed p-vs-intervening-unit contrast.
            # O stands in for every other unit. It is never deleted.
            projection = ['P' if u=='p' else 'O' for u in short]
            assert independent(projection) == ('forced' if flag=='double' else 'absent')
            counts[flag] += 1
            types[flag].add(short)
            docs[flag].add(page)
    out = dict(synthetic_comparisons=checked,fixtures=fixtures,occurrences=counts,
               types={k:len(v) for k,v in types.items()},
               documents={k:len(v) for k,v in docs.items()},all_documents=len(set.union(*docs.values())))
    Path('results/feasibility/cheshire_written_pair.json').write_text(json.dumps(out,indent=2)+'\n','utf8')

if __name__=='__main__':
    main()
