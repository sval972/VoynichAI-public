"""Exact rational stock sums and known-answer vocabulary-history diagnosis."""
from fractions import Fraction
from itertools import product
from math import exp,fsum,log
from pathlib import Path
from types import SimpleNamespace
import json
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import stopped_word_stock as mass
from src.statistics.stopped_extent_words import WordRows
from src.statistics import fixed_width_words as fixed
from tools import vocabulary_history as history

OUT=ROOT/"results/preparation/20261119_vocabulary_history"


def prior(seed):
    rng=np.random.default_rng(seed)
    p=rng.random((4,4,3))+.1
    p/=p.sum(axis=2,keepdims=True)
    return SimpleNamespace(p=p,start=3,alphabet="ab ",index={"a":0,"b":1," ":2})


def rational_probability(rows,word):
    a,b=rows.a,rows.b
    value=Fraction(1)
    for char in word:
        c=rows.law.index[char]
        value*=Fraction.from_float(float(rows.p[a,b,c]))
        a,b=b,c
    return value*Fraction.from_float(float(rows.p[a,b,rows.space]))


def main():
    start=time.monotonic()
    cases=0
    maximum=0.
    for seed in range(3):
        rows=WordRows(prior(seed))
        rows.observe_word("abba")
        for a,b in ((3,3),(0,2),(1,2),(0,1)):
            rows.a,rows.b=a,b
            for width in range(1,6):
                words=["".join(letters) for letters in product("ab",repeat=width)]
                raw={word:rational_probability(rows,word) for word in words}
                total=sum(raw.values(),Fraction(0))
                for stock in (set(),{words[0]},set(words[::2]),set(words)):
                    exact=float(sum((value for word,value in raw.items() if word not in stock),Fraction(0))/total)
                    compiled=mass.compile_stock(stock,"ab ")
                    p=mass.unfamiliar_probability(rows,compiled,width)
                    q=mass.unfamiliar_probability(rows,compiled,width,True)
                    assert abs(p[0]-exact)<1e-12 and abs(q[0]-exact)<1e-12
                    assert abs(p[1]-q[1])<1e-12
                    maximum=max(maximum,p[2],q[2])
                    cases+=1
    extreme=WordRows(prior(17))
    extreme.p[:]=[.005,.005,.99]
    compiled=mass.compile_stock({"a"*512},"ab ")
    p=mass.unfamiliar_probability(extreme,compiled,512)
    q=mass.unfamiliar_probability(extreme,compiled,512,True)
    assert p[0]==q[0]==1 and abs(p[1]-q[1])<1e-9
    assert abs(mass.word_log_probability(extreme,"a"*512,p[1])+512*log(2))<1e-8
    law=prior(31)
    law.p[:]=[.45,.05,.5]
    stock={"aa"}
    compiled=mass.compile_stock(stock,law.alphabet)
    mixture=dict(weights=[.8,0.,.2])
    planted={}
    for name,records in (
        ("allocation",[dict(page=f"o{i}",locus=f"o{i}.1",text="bb") for i in range(160)]),
        ("history",[dict(page="o",locus=f"o.{i}",text="bb") for i in range(160)])):
        native=history.trace(records,["bb"]*160,law,compiled,stock,mixture)
        native_a=history.trace(records,["bb"]*160,law,compiled,stock,mixture,True)
        assert np.max(np.abs(np.array(native["probabilities"])-np.array(native_a["probabilities"])))<1e-12
        output={}
        for mi in range(2):
            expected=[]
            realized=[]
            for draw in range(19):
                texts=fixed.draw(fixed.shapes(records),law,mixture,mi==1,39000+draw)
                trace=history.trace(records,texts,law,compiled,stock,mixture)
                expected.append(fsum(row[mi] for row in trace["probabilities"])/160)
                realized.append(sum(word not in stock for text in texts for word in text.split(" "))/160)
            cell=history.components(1.,fsum(row[mi] for row in native["probabilities"])/160,
                                    fsum(expected)/19,fsum(realized)/19)
            assert cell["allocation_minus_history"]>.1 if name=="allocation" else cell["allocation_minus_history"]<-.1
            output["COPY" if mi else "FRESH"]=cell
        planted[name]=output
    missing=history.components(.75,.5,.25,.25)
    assert missing["allocation_minus_history"]==0 and missing["observed"]-missing["generated_realized"]==.5
    empty=WordRows(law)
    compiled=mass.compile_stock(stock,law.alphabet)
    before=mass.unfamiliar_probability(empty,compiled,2)[0]
    assert before==mass.unfamiliar_probability(empty,compiled,2)[0]
    proof=dict(status="PASS",seconds=time.monotonic()-start,exact_rational_stock_cases=cases,
        maximum_roundoff_projection=maximum,extreme_width512=True,planted=planted,
        equal_components_with_large_failure=missing,actual_payload_reads=0,protected_payload_reads=0)
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"qualification.json").open("x",encoding="utf-8") as f:
        json.dump(proof,f,indent=2)
        f.write("\n")
    print(proof)


if __name__=="__main__":
    try:
        main()
    except BaseException as error:
        import traceback
        OUT.mkdir(parents=True,exist_ok=True)
        with (OUT/"original_failure.json").open("x",encoding="utf-8") as f:
            json.dump(dict(type=type(error).__name__,error=str(error),traceback=traceback.format_exc()),f,indent=2)
            f.write("\n")
        raise
