"""Qualify the enlarged finite donor stock without actual-source admission."""
from collections import Counter
from pathlib import Path
from random import Random
import json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2208 as run

def main():
    start=time.monotonic();rng=Random(2208000)
    forms=["a","b","aa","ab","ba","bb","aaa","aab","aba","abb","baa","bab","bba","bbb"]
    for _ in range(5000):
        page=[rng.choice(forms) for _ in range(rng.randrange(1,8))]
        stock={rng.choice(forms) for _ in range(rng.randrange(9))}
        combined=page+sorted(stock)
        a=run.target_support(combined,page,False)
        assert a==run.target_support(combined,page,True)
        old=run.edits.indexed_support(page)
        assert all(old[w] is None or a[w] is not None for w in old)
        assert all(a[w] is not None for w in set(page)&stock)
        assert all(w not in stock for w in a if a[w] is None)
    assert run.target_support(["ab","cccc"],["ab"],False)["ab"] is None
    assert run.target_support(["ab","cccc","aa"],["ab"],False)["ab"]=="aa"
    assert run.target_support(["ab","ab"],["ab"],False)["ab"]=="ab"
    records=[dict(page="or",locus="or.1",source_word_indices=[1,2,3],text="ab cccc zz")]
    old=dict(words=3,primary=dict(n=2,gain=.6),word_rows=[
        ["or","or.1",1,"ab",True,False,None,-2.,-1.8],
        ["or","or.1",2,"cccc",True,False,None,-2.,-1.6],
        ["or","or.1",3,"zz",True,True,None,-1.,-1.]])
    for audit in (False,True):
        new=run.extend_group(records,old,{"aa"},audit,lambda:None)
        assert new["word_rows"]==old["word_rows"] and new["primary"]==old["primary"]
        assert new["extended_primary"]["n"]==1 and abs(new["extended_primary"]["gain"]-.4)<1e-15
        assert new["extended_donors"]==["aa",None,None]
        assert new["support_transitions"]==dict(NEWLY_COVERED=1,STILL_UNCOVERED=1)
    def view(gain):
        book={str(g):dict(extended_primary=dict(n=10,gain=10*gain)) for g in range(20)}
        return dict(assessment=run.assess(book,0,False))
    for gain,status,result in ((.2,"POSITIVE","FITTING_STOCK_EDIT_UNAVAILABLE_INCREMENT"),
        (-.2,"NEGATIVE","FITTING_STOCK_EDIT_UNAVAILABLE_NEGATIVE"),(0.,"EQUIVALENT","FITTING_STOCK_EDIT_WITHIN_MARGIN")):
        v=view(gain)
        assert v["assessment"]["test"]["status"]==status
        assert run.verdict({name:v for name in run.VIEWS})==result
    assert run.verdict(dict(zip(run.VIEWS,(view(.2),view(-.2)))))=="OPEN_OR_MIXED"
    v=view(.2);v["assessment"]["support"]["passes"]=False
    assert run.verdict({name:v for name in run.VIEWS})=="UNASSESSABLE_FITTING_STOCK_EDIT"
    assert run.assess({"g":dict(extended_primary=dict(n=149,gain=100))},0,False)["test"]["status"]=="UNASSESSABLE"
    result=dict(status="PASS",union_support_cases=5000,old_page_support_monotonicity=True,
        fitting_self_support=True,unfamiliar_absence=True,score_and_page_reference_preserved=True,
        explicit_newly_covered_case=True,verdict_cases=6,source_payload_reads=0,protected_payload_reads=0,
        seconds=time.monotonic()-start)
    run.base.write(run.OUT+"/preparation/qualification.json",result)
    print(json.dumps(result))

if __name__=="__main__":main()
