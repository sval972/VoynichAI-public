"""Reconstruct previously published profile counts only; no panel or outcome reads."""
from pathlib import Path
from hashlib import sha256
from itertools import combinations,product
import re
def verify():
    doc=Path(__file__).resolve().parents[1]/'reports/HAND_SECTION_SHEET_CROSSING.md'
    data=doc.read_bytes()
    assert sha256(data).hexdigest()=='f453d2bac1aafff5c50d10bd8e88ff35b426d16cccab7d8f89b9260b7fffc8b6'
    rows={}
    for line in data.decode().splitlines():
        if not re.match(r'^\| [AB] \|',line):continue
        v,h,i,t,d=map(str.strip,line.split('|')[1:-1])
        key=v+h+i.split(',')[0]
        assert key not in rows and int(t)<=int(d)
        rows[key]=(int(t),int(d))
    # Independent transcription in Currier / attributed hand / illustration order.
    assert rows==dict(A1H=(18,23),A1P=(3,3),A1T=(1,1),A3S=(1,1),
                      B2B=(4,5),B2H=(3,3),B2T=(1,1),B3H=(1,1),B3S=(4,6),B5H=(0,1))
    for k,scope in enumerate(['TRAIN','development']):
        use={p:x[k] for p,x in rows.items() if x[k]}
        count=sum(use.values())
        assert count==[36,45][k]
        assert count-[34,43][k]==2
        assert max(sum((v+h+i) in use for h,i in product(hh,ii))
                   for v,hh,ii in product('AB',combinations('12345',2),combinations('ABCHPSTZ',2)))==3
        print(scope,len(use),count,'one sheet only',sum(n==1 for n in use.values()))
    assert 169-8-23==138
    return rows
if __name__=='__main__':verify()
