"""Check compiled stock paths against the qualified word sampler on all 26 letters."""
from math import exp,fsum,log
from pathlib import Path
from random import Random
from types import SimpleNamespace
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2218 as run
from src.statistics.stopped_extent_words import WordRows

OUT=run.OUT+"/preparation/full_alphabet"


def main():
    start=time.monotonic()
    alphabet=run.core.reference.ALPHABET
    letters=alphabet[:-1]
    classes=len(alphabet)
    states=classes+1
    comparisons=0
    stock_cases=0
    for seed in range(2):
        rng=np.random.default_rng(seed+70)
        probabilities=rng.random((states,states,classes))+.1
        probabilities/=probabilities.sum(axis=2,keepdims=True)
        law=SimpleNamespace(p=probabilities,start=classes,alphabet=alphabet,
                            index={char:i for i,char in enumerate(alphabet)})
        rows=WordRows(law)
        rows.observe_word("zzq")
        words_rng=Random(seed+1818)
        for initial in ((classes,classes),(25,26),(24,25)):
            rows.a,rows.b=initial
            for width in (1,2,4,7,12,512):
                count=3 if width==512 else 40
                stock={"".join(words_rng.choices(letters,k=width)) for _ in range(count)}
                stock.update({"z"*width,"q"*width})
                compiled=run.stock_law.compile_stock(stock,alphabet)
                group=compiled[width]
                p=run.stock_law.unfamiliar_probability(rows,compiled,width)
                a=run.stock_law.unfamiliar_probability(rows,compiled,width,True)
                assert abs(p[0]-a[0])<1e-12 and abs(p[1]-a[1])<1e-9
                harmonics=rows.harmonics(width)[0]
                logs=[]
                for index,word in enumerate(group["words"]):
                    x,y=initial
                    terms=[]
                    for remaining,char in zip(range(width,0,-1),word,strict=True):
                        c=law.index[char]
                        terms.append(log(float(rows.distribution(x,y,remaining,harmonics)[c])))
                        x,y=y,c
                    expected=fsum(terms)
                    head=group["heads"][index]
                    if width==1:
                        observed=log(float(rows.p[initial][head]))+log(float(rows.p[initial[1],head,rows.space]))
                    else:
                        second=group["seconds"][index]
                        observed=log(float(rows.p[initial][head]))+log(float(rows.p[initial[1],head,second]))
                        observed+=fsum(log(float(value)) for value in rows.p.ravel()[group["tails"][index]])
                    observed-=p[1]
                    assert abs(expected-observed)<1e-8
                    logs.append(expected)
                    comparisons+=1
                expected_unfamiliar=1-fsum(exp(value) for value in logs)
                assert abs(expected_unfamiliar-p[0])<1e-12
                stock_cases+=1
    proof=dict(status="PASS",seconds=time.monotonic()-start,
        full_alphabet_stock_cases=stock_cases,independent_Doob_word_path_comparisons=comparisons,
        widths=[1,2,4,7,12,512],high_index_letters_explicit=True,actual_payload_reads=0,protected_payload_reads=0)
    run.write(OUT+"/qualification.json",proof)
    print(proof)


if __name__=="__main__":
    try:
        main()
    except BaseException as error:
        import traceback
        run.write(OUT+"/original_failure.json",dict(type=type(error).__name__,error=str(error),traceback=traceback.format_exc()))
        raise
