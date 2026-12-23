"""Count row constraints from the exposed opening. No Edinburgh answer artifact is loaded."""
from itertools import product
import json
from pathlib import Path

from tools.dee_half_alignment import A,B,OPENING,ROWS,norm


def pairs(upper,lower):
    return [dict(zip(upper+row,row+upper,strict=True)) for row in lower]


def allowed(maps,period,plain,cipher):
    states=[set(range(len(maps))) for _ in range(period)]
    for i,(p,c) in enumerate(zip(plain,cipher,strict=True)):
        states[i%period]&={j for j,m in enumerate(maps) if m[p]==c}
    return states


def invented():
    maps=pairs("ab",["xy","yx"])
    n=0
    for length in range(1,5):
        for plain in product("ab",repeat=length):
            for ct in product("xy",repeat=length):
                expected={s for s in product(range(2),repeat=3)
                          if all(maps[s[i%3]][p]==c for i,(p,c) in enumerate(zip(plain,ct)))}
                states=allowed(maps,3,plain,ct)
                assert set(product(*states))==expected
                for start in range(3):
                    forecast={tuple(maps[s[(start+j)%3]][c] for j,c in enumerate("xy"))
                              for s in product(*states)}
                    assert forecast=={tuple(maps[s[(start+j)%3]][c] for j,c in enumerate("xy"))
                                      for s in expected}
                n+=1
    return n


def main():
    source=Path("tmp/dee597/paper3.txt").read_text("utf8")
    first=source.split("3.1 Transcription of the Ciphertext\nHermeticae Philosophiae medulla.\n")[1].split("[")[0]
    spans=[]
    pos=0
    for line,row in enumerate(first.splitlines(),1):
        for col,text in enumerate(row.split(),1):
            length=len(norm(text))
            if length:
                spans.append((line,col,pos+1,pos+length))
                pos+=length
    ct=norm(first)[:28]
    p=norm(OPENING)[:28]
    maps=pairs(A,ROWS)
    good=allowed(maps,45,p,ct)
    wrong=allowed(maps,45,p.replace("inouo","inuno",1),ct)
    changed=[i+1 for i,(a,b) in enumerate(zip(good,wrong)) if a!=b]
    assert changed==[3,4] and all(len(v)==1 for v in good[:28]+wrong[:28])
    k=next(i for i in range(52,pos+1) if 1+(i-1)%45 in changed)
    line,col,start,end=next(r for r in spans if r[2]<=k<=r[3])
    phases=[(i-1)%45 for i in range(start,end+1)]
    # All rows are pointwise distinct on every ciphertext symbol. Compare row
    # constraints only; the authentic query's letters never enter these tests.
    assert all(len({m[c] for m in maps})==len(maps) for c in A+B)
    assert all(len(good[j%45])==1 for i in phases for j in (i,i+1))
    return dict(invented_exhaustive_cases=invented(),prefix_letters=len(ct),prefix_unique=28,
                changed_phases=changed,locator=[line,col,start,end],recurrent_position=k,
                guaranteed_wrong_prefix_differences=sum(good[i]!=wrong[i] for i in phases),
                guaranteed_late_one_phase_differences=sum(good[i]!=good[(i+1)%45] for i in phases),
                calibrated_table_rows=len(maps),physical_answer_access=False)


if __name__=="__main__":
    print(json.dumps(main(),sort_keys=True))
