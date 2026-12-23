from src.statistics.paired_passage_clues import complete, evaluate, vectors


def test_normalized_overlap_weights():
    assert vectors([["aa","aa"],["a"],["aa","b"],["b"]],[["aa","aa","b"]]).tolist()==[[2,0,4,2]]


def test_complete_chapters():
    data={"B":{"Arabic":{"B.1.1":["a"],"B.2.1":["b"],"B.2.2":["x"],"B.3.1":["x"],"B.3.2a":["x"]},
               "Latin":{"B.1.1":["v"],"B.2.2":["z"],"B.3.1":["v"]}}}
    assert list(complete(data)["B"])==["B.1.1"]


def test_renamed_repeated_types_with_tied_and_wrong_clues():
    def make(book,constant):
        rows={}
        for ch in range(1,19):
            for j in range(1,13):
                forms={"Latin":["x"+str(j)], "Arabic":["y"+str(1 if constant else j)]}
                rows[f"{book}.{ch}.{j}"]=(ch,forms)
        return rows
    a,b=make("A",False),make("B",False)
    redundant,_=evaluate(a,b,"Latin",96,False,1,63)
    assert redundant["accuracy"]==1 and not redundant["passes"]
    # Each tested distinction gets one independent anchor; repeating an anchor
    # many times lets random within-block permutations keep some true links.
    a={f"A.1.{j}":(1,{"Latin":["x"+str(j)],"Arabic":["y"+str(j)]}) for j in range(1,97)}
    for lang in ("Latin","Arabic"):
        good,_=evaluate(a,b,lang,96,True,1,63)
        assert good["accuracy"]==1 and good["passes"] and good["null_mean"]<.9
        flat,_=evaluate(make("A",True),b,lang,96,False,1,31)
        assert flat["accuracy"]==.5 and not flat["passes"]
