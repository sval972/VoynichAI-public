from io import BytesIO
from itertools import cycle
import pytest
from src.statistics import herbal_title_recovery as s
from tools.run_herbal_title_recovery import one_heading


class GuardedBytes(BytesIO):
    def __init__(self,data,low,high):
        super().__init__(data)
        self.low,self.high=low,high
    def read(self,size=-1):
        assert size==1 and self.low <= self.tell() < self.high
        return super().read(size)


def test_only_exact_heading_bytes_and_entities():
    target=b'<h3 class="herb"><i>Rose</i> &amp; thorn</h3>'
    raw=b'NO'+target+b'forbidden'
    for audit in (True,False):
        stream=GuardedBytes(raw,2,len(target)+2)
        words,receipt=one_heading(stream,2,len(raw),audit)
        assert words==["rose","thorn"] and receipt["end"]==len(target)+2


def test_upper_bound_on_bad_heading():
    raw=b"<h3>unfinished"+"CLOSED".encode()
    for audit in (True,False):
        stream=GuardedBytes(raw,0,14)
        with pytest.raises(ValueError):
            one_heading(stream,0,14,audit)


def test_private_symbols_and_separate_windows():
    headings={str(i):["the",f"name{i}"] for i in range(100)}
    bodies={g:["the"]*50+[name]*14+["leaf"]*64 for g,(_,name) in headings.items()}
    q=s.windows(bodies)
    res,rows=s.evaluate(q,s.rankings(q),headings)
    assert res["panels"]["OPEN_BLIND"]["qualifies"] and res["panels"]["LATE_BLIND"]["ceiling"]==0
    assert all(r["BLIND"]["status"]=="NO_SIGNAL" for r in rows["LATE"].values())


def test_catalogue_help_and_wrong_foil():
    heads={str(i):["common",f"n{i}"] for i in range(100)}
    text={g:[f"rare{g}"]*40+[ws[-1]]*24+[f"n{(int(g)+1)%100}"]*64 for g,ws in heads.items()}
    q=s.windows(text)
    res,_=s.evaluate(q,s.rankings(q),heads)
    assert res["panels"]["OPEN_BLIND"]["correct"]==0
    assert res["panels"]["OPEN_CATALOGUE"]["qualifies"]
    assert res["panels"]["LATE_CATALOGUE"]["correct"]==0
    assert s.best({"x":2.,"y":2.})==["x","y"] and not s.best({"x":0.})
