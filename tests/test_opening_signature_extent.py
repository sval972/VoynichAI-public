from src.statistics.opening_signature_extent import prefix, select, assess
from tests.test_marked_opener_returns import row


def test_prefix_and_mask():
    assert prefix(row(1,["da","ol","?"]))==("da","ol")
    assert prefix(row(1,["da","ol","?"],boundaries=["certain","uncertain"])) is None
    assert prefix(row(14,["da","ol"],page="f111r")) is None
    assert prefix(row(2,["da","ol"],line_analysis_exclusions=["linked_fragment"])) is None


def test_select_and_rank():
    rows=[row(1,[],True)]+[row(i,["da","ol"]) for i in (2,3,4)]
    panels,_=select(rows+[dict(r,source_id="IT") for r in rows],{"f2":dict(split="train",pages=["f2r"])})
    assert len(panels["common"])==1
    panel={i:dict(group=str(i//5),words=[("ka","ok"),("da","ok"),("da","ok")]) for i in range(50)}
    for f,expected in (("first_initial",1),("first_terminal",.5),("second_edges",.5)):
        prod=assess(panel,f,False)
        assert prod==assess(panel,f,True) and prod["open_accuracy"]==expected
        assert prod["passes"]==(f=="first_initial")
