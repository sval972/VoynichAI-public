"""Qualify unit-support union accounting and every frozen outcome branch."""
from pathlib import Path
import json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2210 as run

def main():
    start=time.monotonic()
    palettes=run.parameters()
    assert [len(palettes[v]) for v in run.VIEWS]==[46,56]
    assert all(max(map(len,p))==5 for p in palettes.values())
    palette=set("abcdefghijklmnopqrstuvwxyz")|{"aa","bb","cc"}
    records=[dict(page="or",locus="or.1",source_word_indices=[1,2],text="aaaa abba"),
        dict(page="or",locus="or.2",source_word_indices=[1,2],text="xxxx yyyy")]
    rows=[["or","or.1",1,"aaaa",True,False,None,-2.,-1.8],
        ["or","or.1",2,"abba",True,True,None,-1.,-1.],
        ["or","or.2",1,"xxxx",True,False,None,-2.,-1.6],
        ["or","or.2",2,"yyyy",True,True,None,-1.,-1.]]
    old=dict(words=4,word_rows=rows,extended_donors=[None]*4,extended_primary=dict(n=2,gain=.6))
    for audit in (False,True):
        index=None if audit else run.units_model.UnitEditIndex({"cccc"},palette)
        result=run.extend_group(records,old,{"cccc"},palette,index,audit,lambda:None)
        assert result["word_rows"]==rows and result["extended_primary"]==old["extended_primary"]
        assert result["unit_donors"]==["abba","aaaa",None,None]
        assert result["unit_primary"]["n"]==1 and abs(result["unit_primary"]["gain"]-.4)<1e-15
        assert result["unit_transitions"]==dict(NEW_UNIT_COVERED=1,STILL_UNSUPPORTED=1)
    def view(gain):
        book={str(g):dict(unit_primary=dict(n=10,gain=10*gain)) for g in range(20)}
        return dict(assessment=run.assess(book,0,False))
    cases=0
    for gain,expected in ((.2,"UNIT_EDIT_UNAVAILABLE_INCREMENT"),(-.2,"UNIT_EDIT_UNAVAILABLE_NEGATIVE"),
        (0.,"UNIT_EDIT_INCREMENT_WITHIN_MARGIN")):
        v=view(gain)
        assert run.verdict({name:v for name in run.VIEWS})==expected
        assert json.loads(run.encode(v))==v
        cases+=1
    assert run.verdict(dict(zip(run.VIEWS,(view(.2),view(-.2)))))=="OPEN_OR_MIXED";cases+=1
    v=view(.2);v["assessment"]["support"]["passes"]=False
    assert run.verdict({name:v for name in run.VIEWS})=="UNASSESSABLE_UNIT_EDIT_CEILING";cases+=1
    assert run.assess({"g":dict(unit_primary=dict(n=149,gain=100))},0,False)["test"]["status"]=="UNASSESSABLE";cases+=1
    result=dict(status="PASS",verdict_support_cases=cases,all_segmentation_union_both_algorithms=True,
        forecast_and_typed_cohort_unchanged=True,source_specific_frozen_palette=True,
        source_payload_reads=0,protected_payload_reads=0,seconds=time.monotonic()-start)
    run.base.write(run.OUT+"/preparation/qualification.json",result)
    print(json.dumps(result))

if __name__=="__main__":main()
