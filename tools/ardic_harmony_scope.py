"""Author's figure-cell alternatives only. No manuscript transcription or dictionary."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

# Figure 1b, six rows of four cells, read as sets of alternatives.
BASE=[['Ə','A','E'],['B'],['C'],['Ç'],['D'],['G'],['Ğ'],['X'],
      ['I','İ'],['J'],['K'],['L'],['M'],['N'],['O','Ö'],['P','F'],
      ['R'],['S','Ş'],['T'],['U','Ü'],['V','VA'],['W','WÆ','BÆ'],['Y'],['Z']]
BACK=set('AIOU');FRONT=set('EİÖÜ')
def last(s):
    for x in reversed(s):
        if x in BACK:return 'back'
        if x in FRONT:return 'front'
        if x in 'ƏÆ':return 'indeterminate'
    return 'unwritten'

def assess(cells):
    ends={last(''.join(s)) for s in product(*(BASE[i] for i in cells))}
    if ends=={'back'} or ends=={'front'}:return 'forced'
    if ends>={'back','front'}:return 'both'
    return 'uncertain_or_unwritten'

def science():
    frames={str(n):dict(Counter(assess(c) for c in product(range(24),repeat=n))) for n in (1,2)}
    # No fictional selection among the many dictionary or dialect choices.
    # Even granting a known class, each of these visible vowel cells can
    # realize either class. Another legal parse cannot undo a counterexample.
    endings=[0,8,14,19]
    allowed={c:[i for i in endings if any(last(v)==c for v in BASE[i])] for c in ('front','back')}
    assert allowed['front']==allowed['back']==endings
    example=['USAN','ÜŞEN']
    assert {last(w) for w in example}=={'back','front'}
    # Synthetic positive: disjoint output sign sets are required. Absence
    # of a vowel, or an overlapping mark, cannot identify a written grade.
    toy={'front':{1},'back':{2}}
    assert toy['front'].isdisjoint(toy['back']) and not set(allowed['front']).isdisjoint(allowed['back'])
    return dict(base_cells=BASE,finite_stems=frames,eligible_vowel_cell_indices_zero_based=allowed,
        worked_same_printed_word_classes=list(map(last,example)),
        pdf_sha256=sha256(Path('cache/dec04-source/ardic17.pdf').read_bytes()).hexdigest())

if __name__=='__main__':
    result=science()
    Path('results/preparation/ardic_harmony_scope.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['finite_stems'],result['pdf_sha256'])
