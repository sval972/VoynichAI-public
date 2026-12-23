from collections import Counter
import numpy as np
from src.statistics import readable_hidden_context as s


def test_pos_marginal_agrees_with_full_joint_law_after_mask():
    rows=[[("cue","NOUN"),("w","PRON"),("cue","VERB")],[("hub","VERB"),("w","PRON"),("x","X")]]
    books={(g,side):rows for g in ("a","b","held") for side in "rv"}
    forms={k:[[w for w,t in row] for row in rs] for k,rs in books.items()}
    m=s.TaggedFit(books,forms,"held")
    blocked={"x","w"}
    q=m.laws("w",blocked,True)
    for side in range(2):
        joint=np.zeros((2,len(s.TAGS)))
        for w in sorted(m.literal.words.keys()-blocked):
            for t in range(len(s.TAGS)):
                c=[tab["w"][w,t] for tab in m.sides]
                bag=(sum(c)+8*m.base[w][t])/(m.literal.bcount["w"]+8)
                joint[0,t]+=bag
                joint[1,t]+=(c[side]+8*bag)/(m.literal.scount[side]["w"]+8)
        joint/=joint.sum(axis=1)[:,None]
        assert np.allclose(joint,q[side],rtol=1e-12,atol=1e-12)
