"""Constructed inputs exercise the E2375 r02 reviewer's remaining gate branches."""
import pytest

from tools.paired_edge_extraction import agreed_columns
from tools.paired_edges_revision import final_decision, validate_geometry


def geometry():
    left = iter("abcdabcdababx")
    right = iter("efghefghefefe")
    a,b = [],[]
    for i in range(1,17):
        masked = i in (8,10,15)
        a.append(None if masked else next(left))
        b.append("d" if masked else next(right))
    return [a,b,[None,*"abcdefgabcdef",None],list("klmnopqrstuvwxy")]


def test_geometry_stops():
    validate_geometry(*geometry())
    for column,position,new_value in ((0,0,None),(1,0,None),(0,0,"novel"),
                                      (1,0,"novel"),(2,1,None),(2,1,"novel")):
        args = geometry()
        args[column][position] = new_value
        with pytest.raises(ValueError):
            validate_geometry(*args)
    for col in range(4):
        args = geometry()
        args[col].pop()
        with pytest.raises(ValueError):
            validate_geometry(*args)
    # Forward drops the only h plus one a (seven types survive);
    # reverse drops f and a, both repeated (all eight types survive).
    args = geometry()
    args[2] = list("habcdefgabcdefa")
    args[3][0] = args[3][1] = None
    with pytest.raises(ValueError, match="P1 comparison"):
        validate_geometry(*args)


def test_extraction_errors_and_partial_records():
    record = {"locus_number":1,"segments":["a","y"],"invalid_locus":False}
    for rows in ([("IT",record),("IT",record)],[("bad witness",record)],
                 [("IT",dict(record,locus_number=2))]):
        with pytest.raises(ValueError,match="Out-of-range or duplicate"):
            agreed_columns(rows,1,1)
    with pytest.raises(ValueError,match="Missing P3"):
        agreed_columns([("IT",record)],1,1,True)
    for altered in (dict(record,invalid_locus=True),dict(record,segments=[])):
        assert agreed_columns([("IT",record),("ZL",altered)],1,1)==[[None],[None]]
    assert agreed_columns([("IT",record),("ZL",dict(record,segments=["a","y?"]))],1,1)==[["a"],[None]]


def test_tie_and_comparator_vetoes():
    def pair(f,r):
        return {direction:{"n":13,"best":12 if passes else 8,"qualifies":passes}
                for direction,passes in (("forward",f),("reverse",r))}
    details = {"0":{d:{"interleaved":5} for d in ("forward","reverse")}}
    live = {"forward":{"opportunity":{"joint":1}}}
    for aligned,shift,context in ((pair(1,1),pair(0,0),pair(0,0)),
                                  (pair(1,0),pair(0,1),pair(0,0)),
                                  (pair(0,1),pair(0,0),pair(1,0))):
        primary = {"0":aligned,"-1":shift,"1":pair(0,0)}
        assert final_decision(primary,context,details,live)=="UNRESOLVED"
