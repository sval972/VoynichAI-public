from collections import Counter
import numpy as np
from src.statistics.face_local_word_assignment import assignment, evaluate


def test_tied_ranks_and_unequal_page_exposure():
    a,b=Counter("aaaabb"),Counter("aabb")
    x,y=Counter("aaac"),Counter("bcc")
    r=assignment(a,b,x,y,np.random.default_rng(2),True,127)
    assert r["nonconstant"] and r["twice_correct"]>r["pairs"]
    # Scaling either training bag leaves its frequencies and every assignment unchanged.
    q=assignment(Counter("aaaabb"*3),b,x,y,np.random.default_rng(2),True,127)
    assert q==r


def test_no_spelling_difference_gives_exact_ties():
    a,b=Counter("ab"),Counter("aabb")
    r=assignment(a,b,Counter("aaa"),Counter("bb"),np.random.default_rng(2),True,127)
    assert not r["nonconstant"] and set(r["null"])=={r["pairs"]}


def test_exclude_noncanonical_page_groups_and_monotypic_contexts():
    split={'f1':{'pages':['f1r','f1v']},'f2':{'pages':['f2r1','f2v']}}
    book={(g,p,p+'.'+str(i)):['aa','aa'] for g,row in split.items() for p in row['pages'] for i in range(1,5)}
    r,groups=evaluate(book,split,False,1,True,1)
    assert r['eligible_lines']==8 and not groups
