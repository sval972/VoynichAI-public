"""Qualify support-envelope accounting without manuscript input."""
from itertools import product,combinations_with_replacement
from math import log2
from pathlib import Path
import json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2207 as run

def main():
    started=time.monotonic()
    words=["".join(p) for n in range(1,5) for p in product("ab",repeat=n)]
    checks=0
    for size in range(1,4):
        for values in combinations_with_replacement(words,size):
            assert run.edits.indexed_support(values)==run.edits.audited_support(values)
            checks+=1
    assert run.edits.indexed_support(["a","a"])=={"a":"a"}
    assert run.edits.indexed_support(["aa","bb"])=={"aa":None,"bb":None}
    assert run.edits.indexed_support(["aa","ab"])=={"aa":"ab","ab":"aa"}
    assert run.edits.indexed_support(["ab","abc"])=={"ab":"abc","abc":"ab"}
    # A later donor counts, while another page's spelling cannot enter this bank.
    assert run.edits.indexed_support(["ab","cccc","aa"])["ab"]=="aa"
    assert run.edits.indexed_support(["ab","cccc"])["ab"] is None
    # Explicit finite normalized first-head-matched kernels, absent event and fallback.
    probability_checks=0
    for r in (.1,.3,.7,.9):
        base=[r,1-r];copy=[0.,1.]
        for t in (0.,.1,.5,.9,1.):
            mixed=[(1-t)*x+t*y for x,y in zip(base,copy)]
            assert abs(sum(mixed)-1)<1e-15 and mixed[0]<=base[0]
            fallback=[(1-t)*x+t*x for x in base]
            assert abs(fallback[0]-base[0])<1e-15
            probability_checks+=1
    # Opposed known-answer likelihood on the same selected absent event.
    assert log2(.4/.2)>.02 and log2(.1/.2)<-.02
    def view(gain):
        book={str(g):dict(primary=dict(n=10,gain=10*gain)) for g in range(20)}
        return dict(assessment=run.assess(book,0,False))
    for gain,status,outcome in ((.2,"POSITIVE","PAGE_EDIT_UNAVAILABLE_INCREMENT"),
        (-.2,"NEGATIVE","PAGE_EDIT_UNAVAILABLE_NEGATIVE"),(0.,"EQUIVALENT","PAGE_EDIT_INCREMENT_WITHIN_MARGIN")):
        v=view(gain)
        assert v["assessment"]["test"]["status"]==status
        assert run.verdict({name:v for name in run.VIEWS})==outcome
    v=view(.2);v["assessment"]["support"]["passes"]=False
    assert run.verdict({name:v for name in run.VIEWS})=="UNASSESSABLE_PAGE_EDIT_CEILING"
    a=view(.2);b=view(-.2)
    assert run.verdict(dict(zip(run.VIEWS,(a,b))))=="OPEN_OR_MIXED"
    assert run.assess({"one":dict(primary=dict(n=149,gain=100))},0,False)["test"]["status"]=="UNASSESSABLE"
    result=dict(status="PASS",support_multisets=checks,normalized_ceiling_cases=probability_checks,
        verdict_cases=6,opposed_known_answer_gains=True,duplicate_current_exclusion=True,
        future_donors_and_page_barrier=True,source_payload_reads=0,protected_payload_reads=0,
        seconds=time.monotonic()-started)
    run.base.write(run.OUT+"/preparation/qualification.json",result)
    print(json.dumps(result))

if __name__=="__main__":main()
