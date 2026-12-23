from collections import Counter
import gzip, hashlib, io
from random import Random
import pytest
from src.statistics.copiale_count_key import authenticated_prefix, train, score, key_class


def test_bounded_authenticated_prefix():
    records=[(str(i)+" "+"x"*(i+5)+"\n").encode() for i in range(200)]
    blob=gzip.compress(b"".join(records)+b"unread\n"*100000)
    stream=io.BytesIO(blob)
    hashes=[hashlib.sha256(x).hexdigest() for x in records[:41]]
    receipt={}
    assert list(authenticated_prefix(stream,hashes,receipt))==records[:41]
    assert stream.tell()==receipt["compressed_bytes"]<len(blob)
    with pytest.raises(AssertionError):
        list(authenticated_prefix(io.BytesIO(blob),hashes[:-1]+["0"*64],{}))


def test_recover_homophones_without_key():
    rows=[]
    rng=Random(53)
    for p in range(1,61):
        for _ in range(10):
            x=Counter(rng.choices("pqrs",k=10))
            y=Counter(a=x["p"]+x["q"],b=x["r"])
            rows.append((p,x,+y))
    key={c:[dict(kind="LETTER_OR_CHUNK",value=v)] for c,v in zip("pqr","aab")}
    key["s"]=[dict(kind="SPACE_OUTPUT",value="SPACE")]
    assert key_class(key["s"])==("space_only","")
    # Fixed row totals would make a column offset unidentifiable after centering;
    # vary the silent column count as well, without altering the answer.
    for i,(_,x,y) in enumerate(rows): x["s"]+=i%5
    for audit in (False,True):
        fit=train(rows,0,"LINE",audit)
        assert fit["mapping"]=={"p":"a","q":"a","r":"b","s":""}
        assert score(rows,0,fit,key)["whole_bags_exact"]==300
        assert train(rows,0,"SHUFFLE",audit)["mapping"]!=fit["mapping"]
