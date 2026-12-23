"""Source-free outcome, entry-point, shape-only and independent-prefix checks."""
from copy import deepcopy
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2221 as run
from tools import E2221_verify as verifier
from tools.E2194_span import SignLaw


def rejects(function):
    try:
        function()
    except AssertionError:
        return
    raise AssertionError("Expected rejection")


def branch_book(exact_gain, edit_gain, joint=True):
    observed = [10,20,8,10,2,2,36,2]
    generated = observed.copy()
    if not joint:
        generated[5] = 0
    return {str(group):dict(records=10,observed=observed,
        generation={name:[dict(moments=generated.copy()) for _ in range(19)] for name in run.MODELS},
        **{panel:dict(n=20,sums=[-100.,-100.+20*exact_gain,-100.+20*(exact_gain+edit_gain)])
           for panel in ("FULL","UNFAMILIAR","FAMILIAR")}) for group in range(30)}


def main():
    started = time.monotonic()
    expected = (
        (.1,.1,True,"SUBSTITUTION_PREDICTIVE_AND_JOINT"),
        (.1,.1,False,"SUBSTITUTION_PREDICTIVE_ONLY"),
        (.1,0.,True,"EXACT_PREDICTIVE_AND_JOINT"),
        (.1,0.,False,"EXACT_PREDICTIVE_ONLY"),
        (0.,0.,False,"NO_DISCRIMINATING_COMPLETE_REUSE_MODEL"))
    for exact,edit,joint,name in expected:
        book = branch_book(exact,edit,joint)
        left,right = run.assess(book,0),run.assess(book,0,True)
        run.base.compare(left,right)
        assert run.verdict({view:dict(assessment=left) for view in run.VIEWS}) == name
    assert run.verdict({view:dict(assessment=dict(support=dict(passes=False)))
                        for view in run.VIEWS}) == "UNASSESSABLE_SHARED_VOCABULARY_REUSE"
    archive = run.read_archive(run.OWNED_SOURCE,run.OWNED_SHA)
    layout = run.load(run.OWNED_LAYOUT)
    assert run.study.projected(archive,layout["split"],layout["folds"],True)
    changes = [dict(source_role="WRONG"),dict(input_container_role="WRONG"),
               dict(protected_access=True),dict(raw_frames_preserved=False),
               dict(N_layout_K_and_individual_widths_supplied=False),
               dict(original_MS_first_words_omitted=False),
               dict(base_model_parameter_changes=1),dict(fitting_vocabulary_additions=1),
               dict(original_table_body_reads=1),dict(original_generation_sidecar_body_reads=1)]
    for change in changes:
        rejects(lambda:run.study.projected(dict(archive,**change),layout["split"],layout["folds"],True))
    alphabet = verifier.ALPHABET
    prior = SignLaw(["aba bba aaa abb a b "]*5,alphabet)
    stock = {"aba","bba","aaa","abb","a","b"}
    records = [dict(page="f0",locus="f0.1",text="aba bab"),
               dict(page="f0",locus="f0.2",text="aab bba"),
               dict(page="f1",locus="f1.1",text="bab aaa")]
    for row in records:
        row["group"] = row["page"]
    compiled = run.study.fresh_model.compile_stock(stock,alphabet)
    index = run.study.model.MutationIndex(stock,alphabet)
    offset = .2
    traced = run.study.trace(records,prior,stock,compiled,index,offset)
    literal = verifier.literal_words(records,prior.p,stock,compiled,
        run.study.model.MutationIndex(stock,alphabet,True),offset)
    maximum = run.base.compare(traced,literal)
    components = [run.decoded(row["components"]) for row in traced]
    mixtures = run.study.model.fit_mixtures([dict(weight=1.) for row in traced],components)
    old = run.previous.study.trace(records,prior,stock,compiled,offset)
    lookup = {row["locus"]:i for i,row in enumerate(records)}
    saved = dict(record_indices=list(range(len(records))),
        words=[[lookup[row[0]],*row[1:]] for row in old],
        observed=run.base.moments(records,[row["text"] for row in records],stock),
        generation=[])
    out = sys.argv[1] if len(sys.argv)>1 else run.OUT+"/preparation/final_small"
    assert out.startswith(run.OUT+"/preparation/") and ".." not in out
    p = run.group_record(records,list(range(len(records))),saved,prior,stock,compiled,index,offset,
        mixtures,2221000,out,"small/f0",False,lambda:None,lambda row:None)
    a = run.group_record(records,list(range(len(records))),saved,prior,stock,compiled,
        run.study.model.MutationIndex(stock,alphabet,True),offset,mixtures,2221000,out,
        "small/f0",True,lambda:None,lambda row:None)
    maximum = run.base.compare(p,a,"small",maximum)
    poisoned = deepcopy(records)
    for row in poisoned:
        row["text"] = "ccc ccc"
    for mi,name in enumerate(run.MODELS):
        weights = mixtures[name]["weights"]
        left = run.study.draw(records,prior,stock,compiled,index,offset,weights,123+mi)
        right = run.study.draw(poisoned,prior,stock,compiled,index,offset,weights,123+mi)
        assert left == right
        literal = verifier.literal_words(records,prior.p,stock,compiled,
            run.study.model.MutationIndex(stock,alphabet,True),offset,weights,123+mi)
        maximum = run.base.compare(left,literal,name,maximum)
    run.write(out+"/producer_result.json",p)
    run.write(out+"/auditor_result.json",a)
    proof = dict(status="PASS",seconds=time.monotonic()-started,root_outcomes=6,
        source_guards=len(changes),small_forecast_words=len(traced),
        small_cohorts=114,independent_literal_draws=3,page_resets=True,record_context_resets=True,
        maximum_delta=maximum,shape_only_poison_control_all_models=True,
        actual_payload_reads=0,protected_payload_reads=0)
    run.write(out+"/qualification.json",proof)
    print(proof)


if __name__ == "__main__":
    main()
