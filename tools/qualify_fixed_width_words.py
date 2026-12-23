"""Exact owned probabilities, cache boundaries and supplied-shape controls."""
from collections import Counter
from itertools import product
from math import exp,fsum,log
from pathlib import Path
from types import SimpleNamespace
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2217 as run
from tools.E2217_verify import scalar_draw

OUT="results/preparation/20261119_fixed_width_words"


def prior_fixture(seed):
    rng=np.random.default_rng(seed)
    p=rng.random((4,4,3))+.1
    p/=p.sum(axis=2,keepdims=True)
    return SimpleNamespace(p=p,start=3,alphabet="ab ",index={"a":0,"b":1," ":2})


def records_for(letters,width_vectors):
    records=[]
    offset=0
    for ri,widths in enumerate(width_vectors):
        words=[]
        for width in widths:
            words.append("".join(letters[offset:offset+width]))
            offset+=width
        records.append(dict(page="o",locus="o."+str(ri+1),text=" ".join(words)))
    return records


def main():
    start=time.monotonic()
    comparisons=0
    distributions={}
    for seed in range(3):
        prior=prior_fixture(seed)
        for widths in ([[1,1],[2]],[[2],[1,2]]):
            size=sum(sum(row) for row in widths)
            widths_law=run.core.model.ExtentLaw(Counter(width for row in widths for width in row),len(widths))
            for weight in (0.,.2,.8):
                mixture=dict(weights=[1-weight,0.,weight])
                probabilities=[[],[]]
                for letters in product("ab",repeat=size):
                    records=records_for(letters,widths)
                    cases=run.reference.cases(records,prior,widths_law)
                    scores=[run.reference.forecast(case,mixture) for case in cases]
                    for mi in range(2):
                        value=fsum(score[mi+1]*log(2)-case["stopped_width"] for score,case in zip(scores,cases,strict=True))
                        probabilities[mi].append(exp(value))
                    comparisons+=1
                assert max(abs(fsum(values)-1) for values in probabilities)<1e-12
                if weight==0:
                    assert max(abs(p-q) for p,q in zip(*probabilities,strict=True))<1e-12
                if seed==0 and widths==[[1,1],[2]] and weight==.8:
                    distributions=dict(fresh=probabilities[0],copy=probabilities[1])
    left=fsum(p*log(p/q,2) for p,q in zip(distributions["copy"],distributions["fresh"],strict=True))
    right=fsum(q*log(q/p,2) for p,q in zip(distributions["copy"],distributions["fresh"],strict=True))
    assert min(left,right)>.01
    # A deterministic out-of-family vector retains positive mass outside its one outcome.
    assert max(distributions["fresh"])<.9 and max(distributions["copy"])<.9
    prior=prior_fixture(17)
    records=records_for(list("abbaabab"),[[2,2],[2,2]])
    layout=run.model.shapes(records)
    paired=0
    for seed in range(10):
        for weight in (0.,.2,.8):
            mixture=dict(weights=[1-weight,0.,weight])
            for copying in (False,True):
                p=run.model.draw(layout,prior,mixture,copying,seed)
                a=scalar_draw(layout,prior,mixture,copying,seed)
                assert p==a
                assert run.model.shapes([dict(row,text=text) for row,text in zip(records,p,strict=True)])==layout
                paired+=1
            if weight==0:
                assert run.model.draw(layout,prior,mixture,False,seed)==run.model.draw(layout,prior,mixture,True,seed)
    poisoned=[dict(row,text=" ".join("b"*len(word) for word in row["text"].split(" "))) for row in records]
    assert run.model.shapes(poisoned)==layout
    for copying in (False,True):
        assert run.model.draw(run.model.shapes(poisoned),prior,dict(weights=[.2,0.,.8]),copying,18)==run.model.draw(layout,prior,dict(weights=[.2,0.,.8]),copying,18)
    memory=run.model.Memory()
    memory.observe("aa",False)
    memory.observe("b"*510,False)
    assert memory.word_counts(2)==Counter({"aa":1})
    memory.observe("a",False)
    assert memory.word_counts(2)==Counter()
    long_records=[dict(page="o",locus=f"o.{i}",text="a"*200+" "+"b"*20) for i in range(5)]
    for copying in (False,True):
        p=run.model.draw(run.model.shapes(long_records),prior,dict(weights=[.1,0.,.9]),copying,717)
        a=scalar_draw(run.model.shapes(long_records),prior,dict(weights=[.1,0.,.9]),copying,717)
        assert p==a
    proof=dict(status="PASS",seconds=time.monotonic()-start,complete_width_vector_normalizations=18,
               enumerated_vectors=comparisons,opposed_expected_bit_gains=[left,right],
               independent_complete_draws=paired+2,zero_copy_controls=10,shape_poison_controls=2,
               exact_512_address_boundary_cases=2,missing_family_maximum_probabilities=[
                   max(distributions["fresh"]),max(distributions["copy"])],actual_payload_reads=0,protected_payload_reads=0)
    run.write(OUT+"/qualification.json",proof)
    print(proof)


if __name__=="__main__":
    try:
        main()
    except BaseException as error:
        import traceback
        run.write(OUT+"/original_failure.json",dict(type=type(error).__name__,error=str(error),traceback=traceback.format_exc()))
        raise
