"""Source-free arithmetic, support, posterior and compactness qualification."""
from collections import Counter
from itertools import product,combinations_with_replacement
from math import fsum,log2
from pathlib import Path
import json,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import readable_edit_ceiling as model
from src.statistics import page_edit_support as edits
from tools.E2198_span import SparseSignLaw,extend_pool
from tools.E2200_models import AdaptiveRows

OUT=ROOT/"results/preparation/20261119_readable_edit_ceiling"

def main():
    started=time.monotonic()
    words=["".join(v) for n in range(1,5) for v in product("ab",repeat=n)]
    legacy=0
    for size in range(1,4):
        for values in combinations_with_replacement(words,size):
            assert edits.indexed_support(values)==edits.audited_support(values)
            legacy+=1
    alphabet_words=["",*words,"á","á","A","\x00"]
    distances=0
    for a in alphabet_words:
        for b in alphabet_words:
            assert model.one_edit_or_equal(a,b)==(edits.edit_distance(a,b)<=1)
            distances+=1
    # This source-free case has an outside-vocabulary, one-edit-impossible target.
    records=[dict(words=[["acaca","acaca"],["bcbcb","bcbcb"]]),
        dict(words=[["acaca","acaca"],["bcbcb","bcbcb"]]),
        dict(words=[["cccc","cccc"],["zzzz","zzzz"]])]
    texts=["a b acaca","a b"]
    alphabet=tuple(sorted(set(" abcz")))
    law=SparseSignLaw(texts,alphabet)
    stocks=[{"a","b","acaca"}]*2
    laws={form:(law,stock) for form,stock in zip(model.FORMS,stocks)}
    indexes=[edits.WordSupportIndex(stock) for stock in stocks]
    params=[dict(onset=.1+.05*j,persistence=.2+.03*j) for j in range(10)]
    selected,coverage,proof=model.eligible_positions(records,stocks,indexes)
    assert selected=={(2,0)} and coverage=={"UU":1}
    assert (selected,coverage,proof)==model.eligible_positions(records,stocks,indexes,True)
    produced=model.page_scores(records,laws,params,indexes)
    audited=model.page_scores(records,laws,params,indexes,True)
    assert produced["primary"][0][:2]==[2,0] and produced["n"]==1
    assert np.max(abs(np.array(produced["primary"])-np.array(audited["primary"])))<1e-9
    assert np.max(abs(np.array(produced["component_totals"])-np.array(audited["component_totals"])))<1e-9
    # Direct cumulative component likelihoods independently check every selected remainder.
    direct=[]
    reset=[]
    for fi in range(2):
        learned=AdaptiveRows(law)
        pool=[];cumulative=np.zeros(10)
        for ri,row in enumerate(records):
            text=" ".join(pair[fi] for pair in row["words"])
            q=learned.path(text)
            inc=model.local.components(text,q,pool,[p["onset"] for p in params],[p["persistence"] for p in params],True)
            offset=0
            for wi,pair in enumerate(row["words"]):
                word=pair[fi];final=wi+1==len(row["words"]);stop=offset+len(word)+(not final)
                if (ri,wi) in selected:
                    for panel in range(2):
                        ix=slice(panel*5,(panel+1)*5)
                        first=cumulative[ix]+inc[ix,:offset+1].sum(axis=1)
                        last=cumulative[ix]+inc[ix,:stop].sum(axis=1)
                        value=model.local.log_sum(last,True)-model.local.log_sum(first,True)
                        value-=fsum(log2(x) for x in q[offset+1:stop])
                        direct.append(value)
                        reset.append(model.local.log_sum(inc[ix,:stop].sum(axis=1),True)-
                            model.local.log_sum(inc[ix,:offset+1].sum(axis=1),True)-
                            fsum(log2(x) for x in q[offset+1:stop]))
                offset=stop
            cumulative+=inc.sum(axis=1)
            pool=extend_pool(pool,text)
    assert np.max(abs(np.array(direct)-produced["primary"][0][2:]))<1e-9
    assert max(abs(a-b) for a,b in zip(direct,reset))>1e-6
    # Changing a fitting stock removes eligibility without modifying forecasts.
    newer=[stock|{"cccc"} for stock in stocks]
    assert model.eligible_positions(records,newer,[edits.WordSupportIndex(s) for s in newer])[0]==set()
    # Pages remain separate, while later records on the same page can supply a donor.
    earlier=[dict(words=[["abcd","abcd"],["zzzz","zzzz"]])]
    later=earlier+[dict(words=[["abce","abce"],["yyyy","yyyy"]])]
    empty=[set(),set()];empty_indexes=[edits.WordSupportIndex([])]*2
    assert (0,0) in model.eligible_positions(earlier,empty,empty_indexes)[0]
    assert (0,0) not in model.eligible_positions(later,empty,empty_indexes)[0]
    # All cases preserve literal Unicode, including the inherited encoded internal space.
    odd=["Áa","Áa","x\x00y","á","a"]
    assert model.direct_support(odd,odd)==edits.audited_support(odd)
    # All selected entries, even extreme finite IEEE numbers and maximal source indices, fit160bytes.
    for number in (0.,-1.,sys.float_info.max,-sys.float_info.max,sys.float_info.min,5e-324):
        row=[7984,46175,*([number]*4)]
        assert len(json.dumps(row,separators=(",",":")).encode())<=160
    maximum=7*1024**2+46176*160+1024**2
    assert maximum<16*1024**2
    OUT.mkdir(parents=True,exist_ok=True)
    result=dict(status="PASS",legacy_support_multisets=legacy,exact_distance_cases=distances,
        paired_primary_positions=1,independent_posterior_remainders=4,
        shared_page_rate_differs_from_run_reset=True,stock_union_and_future_page_barriers=True,
        Unicode_and_internal_space_encoding_preserved=True,maximum_planned_main_bytes=maximum,
        initial_ad_hoc_distance_count_label="Printed1296 initially, actual loop1225. Recomputed count is authoritative.",
        source_payload_reads=0,protected_payload_reads=0,seconds=time.monotonic()-started)
    (OUT/"mathematical_qualification.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(json.dumps(result))

if __name__=="__main__":main()
