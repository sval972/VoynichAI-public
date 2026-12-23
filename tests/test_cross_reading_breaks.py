from hashlib import sha256
from src.statistics.cross_reading_breaks import extract,assess,forecasts
from tests.test_marked_opener_returns import row


def test_accepted_coordinates_and_separate_labels():
    ev=[dict(row(i,["da","ol"],i==1),source_line_end=i) for i in (1,2,3)]
    rows=ev+[dict(r,source_id="IT") for r in ev]
    fg=[]
    for i in (1,2,3):
        raw=f"<f2r.{i},+P0;F>A.B"
        fg.append(dict(group="f2",key=["f2r",f"f2r.{i}"],kind="P0",disposition="OUTSIDE_3_TO_64",
                       source_exclusions=[],raw_source_lines=raw,raw_lines_sha256=sha256(raw.encode()).hexdigest(),
                       source_lines=[i,i]))
    split={"f2":dict(split="train",pages=["f2r"])}
    books,stats=extract(fg,rows,split,False)
    assert (books,stats)==extract(fg,rows,split,True)
    assert stats["eva_fsg_marks"]=={"1_0":1,"0_0":1}
    fg[1]["source_exclusions"]=["linked_fragment"]
    assert not extract(fg,rows,split,False)[0]["FSG"]


def test_probabilities_and_no_page_count():
    book={}
    for i in range(12):
        for j in range(64):
            short=(j%4==0)
            special=(j%7 in (0,2))
            book[str(i),str(i)+"r",j]=dict(width=2 if short else 8,sign="X" if special else "Y",
                                          mark=short and special)
    result,preds=assess(book,False)
    assert (result,preds)==assess(book,True)
    assert result["eligible"] and result["precision"]==result["recall"]==1
    train=[dict(width=1,sign="A",shifted="A",mark=True),dict(width=0,sign="B",shifted="B",mark=False)]
    q=dict(width=1,sign="A",shifted="B",mark=False)
    assert list(forecasts(train,[q],False))[0][1]==list(forecasts(train,[dict(q,mark=True)],True))[0][1]


def test_four_confusion_cells_and_missing_denominators():
    from src.statistics.cross_reading_breaks import confusion_label
    assert [confusion_label(a,b) for a in (False,True) for b in (False,True)]==[
        "true_negative","false_positive","false_negative","true_positive"]
    result,_=assess({("g","p",1):dict(width=2,sign="a",mark=False),
                     ("h","q",1):dict(width=2,sign="a",mark=False)},False)
    assert result["precision"] is None and result["recall"] is None
    assert result["confusion"]["joint"]=={"true_negative":2}
