"""Closed illustration controls for Ardic section 8. No manuscript input."""
from itertools import permutations
from pathlib import Path
import json
from tools.ardic_harmony_scope import BASE

PHRASE = ("ikiz", "iki", "söz", "eri", "üçer", "ocak")
# These are the authors' glossed word sequences paired with the five printed
# strips. They are the key in the self-lookup control, never independent grades.
ILLUSTRATED = (("ikiz",), ("iki", "söz"), ("eri",), ("üçer",), ("ocak",))


def pattern(w):
    return tuple(w.index(c) for c in w)


def display_lookup(words, hidden):
    blocks = ((words[0],), words[1:3], (words[3],), (words[4],), (words[5],))
    remaining = [None if i==hidden else code for i,code in enumerate(range(5))]
    candidates = []
    for choice in range(5):  # every strip incl. repeats; no used-once hint
        trial = remaining.copy()
        trial[hidden] = choice
        if all(ILLUSTRATED[code] == word_block for code,word_block in zip(trial,blocks)):
            candidates.append(choice)
    return candidates


def control():
    candidates = sorted(set(x for x in permutations(PHRASE)
                        if all(pattern(a)==pattern(b) for a,b in zip(PHRASE,x))))
    assert len(candidates)==4
    results=[dict(words=q,masked=[display_lookup(q,k) for k in range(5)]) for q in candidates]
    assert sum(all(r['masked']) for r in results)==1
    # Section 8 prints these full-block readings. Keep them separate from the
    # normalized phrase. All five OC- spellings share a printed strip.
    offered = (("İKZ","IQIZ","İQİZ"),("2 SZ",),("ER","ERİ","ERÜ"),
               ("3-ER","ÜÇ ER"),("OÇEK","OÇEKİ","ÖÇEK","OÇAK","OCAK"))
    # Independently encode the elementary spelling with Fig. 1b. This supplies
    # a competing construction for an entire gloss when length is unconstrained.
    def elementary(s):
        return [[i+1 for i,row in enumerate(BASE) if c in row] for c in s]
    parts={s:elementary(s) for s in ("İKİZ","İKİ","SÖZ","ERİ","ÜÇ","ER","OCAK")}
    assert all(all(options for options in v) for v in parts.values())
    # Only the requested exact readings ER, ERİ and ÜÇ are transcribed here.
    # Every Fig. 1c box was checked. Row-major, left to right, top to bottom.
    boxes = [("ER","ERİ"), (), (), (), (), (), (), (), (), (), (), (), (), (), ()]
    seal_candidates={w:[i+1 for i,box in enumerate(boxes) if w in box]
                     for w in ("ERİ","ER","ÜÇ")}
    assert seal_candidates=={"ERİ":[1],"ER":[1],"ÜÇ":[]}
    return dict(conditional_single_box_matches=seal_candidates,printed_boxes=len(boxes),
                word_permutation_trials=results,source_reading_options=offered,
                elementary_letters=parts,independent_real_phrase_controls=0,
                exact_sources_for_other_directions=0)


if __name__=="__main__":
    r=control()
    Path("results/preparation/ardic_printed_edges.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print([(list(row['words']),list(map(len,row['masked']))) for row in r['word_permutation_trials']])
