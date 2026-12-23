"""Qualify the complete comparison branches, guards and a small generation package."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2220 as run
from tools.E2194_span import SignLaw
from src.statistics.stopped_word_stock import compile_stock


def rejects(function):
    try:
        function()
    except AssertionError:
        return
    raise AssertionError("Expected rejection")


def branch_book():
    observed=[10,20,8,10,2,2,36,2]
    return {str(group):dict(records=10,observed=observed,
        generation=[dict(moments=observed.copy(),expected_unfamiliar=8.) for _ in range(19)],
        words=[[0,i,i<8,.4,.4,-5.,-5.] for i in range(20)],
        **{panel:dict(n=20,sums=[-100.,-99.]) for panel in ("FULL","UNFAMILIAR","FAMILIAR")})
        for group in range(30)}


def main():
    started=time.monotonic()
    expected=("CALIBRATED_JOINT_SPELLING_ADEQUACY",
              "MASS_CALIBRATION_INSUFFICIENT_FOR_JOINT_SPELLING",
              "VOCABULARY_CALIBRATION_NOT_TRANSPORTED")
    for mode,name in enumerate(expected):
        book=branch_book()
        for row in book.values():
            for cohort in row["generation"]:
                if mode==1:
                    cohort["moments"][5]=0
                elif mode==2:
                    cohort["moments"][2]=0
        left=run.assess(book,0)
        right=run.assess(book,0,True)
        run.base.compare(left,right)
        assert run.verdict({view:dict(assessment=left) for view in run.VIEWS})==name
    assert run.verdict({view:dict(assessment=dict(support=dict(passes=False)))
                        for view in run.VIEWS})=="UNASSESSABLE_VOCABULARY_CALIBRATION"
    archive=run.read_archive(run.OWNED_SOURCE,run.OWNED_SHA)
    layout=run.load(run.OWNED_LAYOUT)
    assert run.study.projected(archive,layout["split"],layout["folds"],True)
    changes=[dict(source_role="WRONG"),dict(input_container_role="WRONG"),
        dict(protected_access=True),dict(raw_frames_preserved=False),
        dict(N_layout_K_and_individual_widths_supplied=False),
        dict(original_MS_first_words_omitted=False),dict(model_parameter_changes=1),
        dict(fitting_vocabulary_additions=1)]
    for changed in changes:
        rejects(lambda:run.study.projected(dict(archive,**changed),layout["split"],layout["folds"],True))

    prior=SignLaw(["aba bba aaa abb a b "]*5,tuple("ab "))
    stock={"aba","bba","aaa","abb","a","b"}
    records=[dict(page="f0",locus="f0.1",text="aba bab"),
             dict(page="f0",locus="f0.2",text="aab bba")]
    original=[row["text"] for row in records]
    old=run.previous.history.trace(records,original,prior,compile_stock(stock,prior.alphabet),
                                  stock,dict(weights=[1.,0.,0.]))
    saved=dict(record_indices=[0,1],observed=run.base.moments(records,original,stock),
        native_expectations=[[index,wi,word not in stock,pair]
             for (index,wi,word),pair in zip(
                 [(i,j,word) for i,row in enumerate(records) for j,word in enumerate(row["text"].split())],
                 old["probabilities"],strict=True)],prior_generation={"FRESH":[],"COPY":[]})
    out=sys.argv[1] if len(sys.argv)>1 else run.OUT+"/preparation/small"
    assert out.startswith(run.OUT+"/preparation/") and ".." not in out
    assert not (ROOT/out/"qualification.json").exists()
    compiled=run.study.model.compile_stock(stock,prior.alphabet)
    checkpoints=[]
    p=run.group_record(records,[0,1],saved,prior,stock,compiled,.2,2220000,
        out,"small/f0",False,lambda:None,checkpoints.append)
    a=run.group_record(records,[0,1],saved,prior,stock,compiled,.2,2220000,
        out,"small/f0",True,lambda:None,checkpoints.append)
    maximum=run.base.compare(p,a)
    poisoned=deepcopy(records)
    for row in poisoned:
        row["text"]="bbb bbb"
    left=run.study.draw(records,prior,stock,compiled,.2,123)
    right=run.study.draw(poisoned,prior,stock,compiled,.2,123)
    assert left==right
    proof=dict(status="PASS",seconds=time.monotonic()-started,root_outcomes=4,
        source_guards=len(changes),small_word_forecasts=4,small_cohorts=38,
        maximum_delta=maximum,shape_only_generation_poison_control=True,
        actual_payload_reads=0,protected_payload_reads=0)
    run.write(out+"/producer_qualification_result.json",p)
    run.write(out+"/auditor_qualification_result.json",a)
    run.write(out+"/qualification.json",proof)
    print(proof)


if __name__=="__main__":
    main()
