from src.statistics.marked_line_parity import select, analyze, initial
from tests.test_marked_opener_returns import row


def test_projection_and_phase():
    assert initial(row(1,["d[?]"]))=="d"
    assert initial(row(1,["[d:y]"])) is None
    assert initial(row(14,["d"],page="f111r")) is None
    records=[row(1,[],True)]+[row(i,["d"]) for i in range(2,7)]
    panels,_=select(records,{"f2":dict(split="train",pages=["f2r"])})
    assert panels["ZL"]["f2r",1]["signs"]==("d",)*4
    records[4]["line_analysis_exclusions"]=["linked_fragment"]
    assert not select(records,{"f2":dict(split="train",pages=["f2r"])})[0]["ZL"]


def test_discrimination():
    for design,expected in (("relative","mark_reset_transfer"),("absolute","page_parity_transfer"),
                            ("short","early_contrast_without_worthwhile_late_transfer")):
        panel={}
        for i in range(80):
            ab=("a","b") if design!="absolute" or i%2==0 else ("b","a")
            late=ab if design!="short" else ("a","a")
            panel[i]=dict(group=str(i//8),anchor=i,signs=ab+late)
        prod=analyze(panel,False)
        assert prod==analyze(panel,True) and prod["verdict"]==expected
