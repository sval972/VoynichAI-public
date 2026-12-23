from itertools import permutations
from collections import Counter

from tools.forward_column_controls import KEYS, encode, estimates, tokens
from tools.entry_body_controls import inputs,near,role,summary
from tools.column_entry_replay import panel_null


def test_forward_completion_and_order_invariance():
    assert tokens("Jūs VĪTA K W") == ["ius","uita","k","w"]
    left=KEYS["left"]
    for letters in permutations(("z","y","q")):
        full=left|dict(zip("lmi",letters))
        assert encode("habet",full)=="cdaob" and encode("f",full)=="in"
    model={"left":{"et":.2,"est":.1},"right":{"ut":.2,"qui":.1}}
    observed=["ob","bp","opb","ob","sbc"]
    assert estimates(observed,model)==estimates(observed[::-1],model)


def test_symmetric_removal_and_hidden_gap():
    vocab=["lune","matiere","livre","papier","argent","grain","bleu","route",
           "calcaire","quartz","tendre","lait","fleur","tronc","fer","cuivre",
           "gomme","toile","broderie","cire","mer","chemin","outre","eau"]
    cues=[w for w in vocab if role(w)==0][:6]
    ans=[w for w in vocab if role(w)==1 and all(not near(w,c) for c in cues)][:6]
    left=cues[:3]+["¤"]*5+["hidden"]*4+ans*2
    right=cues[3:]+["¤"]*5+["forbidden"]*4+ans[::-1]*2
    assert len(left)>=24 and len(right)>=24
    first=inputs([left,right])
    assert first is not None and inputs([right,left])==tuple(type(v)(reversed(v)) for v in first)
    assert all(len(ws)==3 for role_lists in first for ws in role_lists)
    assert near("gomme","gome") and near("grain","grains")
    assert inputs([["¤"]*24]) is None


def test_small_joint_relabel():
    rows=[dict(page=i,block=i//2,call=[1,0,0]) for i in range(4)]
    assert panel_null(rows,"block")==[1,4]
    assert summary(rows)[0]=={"correct":4,"wrong":0,"abstain":0}
