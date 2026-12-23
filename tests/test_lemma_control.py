from itertools import product
import pytest

from src.statistics import lemma_control as study


def word(idx,form,lemma,pos="NOUN",feats="_"):
    return "\t".join(map(str,(idx,form,lemma,pos,"_",feats,0,"root","_","_")))


def test_insertion_matches_literal_deletion_without_casefold():
    forms=["".join(s) for n in range(1,5) for s in product("aAá",repeat=n)]
    for x,y in product(forms,repeat=2):
        assert study.insertion(x,y)==(x in {y[:k]+y[k+1:] for k in range(len(y))})


def test_scored_token_and_annotation_identity():
    rows=[word(1,"rosa","rosa",feats="Case=Nom"),word(2,"rosam","rosa",feats="Case=Acc"),
          word(3,"rosam","rosam",feats="Case=Acc"),word(4,"lumen","lumen"),word(5,"longe","longe","ADV"),
          word("6-7","mecum","_"),word(6,"me","ego"),word(7,"cum","cum"),word("7.1","ut","ut"),
          word(8,"rosa","_"),word(9,".","."),word(10,"Rosa","Rosa")]
    raw=("# sent_id = known\n"+"\n".join(rows)+"\n").encode()
    data=study.analyze(raw)
    assert data==study.analyze(raw,True)
    source=data["sentences"][0]
    assert source["source_id"]=="known"
    assert source["strata"]==[[1,"rosa","NOUN",2,1,1,1,0,0]]
    assert data["row_dispositions"]==dict(eligible=6,multiword_range=1,multiword_component=2,
                                         empty_node=1,missing_annotation=1,nonalphabetic=1)
    assert study.assessment(data)["status"]=="INSUFFICIENT_SUPPORT"


def controlled_summary(mode):
    rows=[]
    for i in range(1600):
        s=1 if mode=="positive" or mode=="mixed" and (i//100)%2 else 0
        c=1 if mode=="negative" or mode=="mixed" and not (i//100)%2 else 0
        rows.append(dict(ordinal=i,block=i//100,strata=[[1,str(i),"NOUN",1,s,0,1,c,0]]))
    return dict(sentences=rows,distinct_informative_anchors=len(rows))


@pytest.mark.parametrize("mode,expected",[("positive","LEMMA_ENRICHMENT"),("negative","LEMMA_DEPLETION"),
                                          ("equal","WITHIN_BAND"),("mixed","OPEN")])
def test_group_decisions(mode,expected):
    data=controlled_summary(mode)
    assert study.assessment(data)["status"]==study.assessment(data,True)["status"]==expected
