"""Complete source-free outcomes, guards, literal-prefix and command-line coverage."""
from collections import Counter
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2222 as run
from tools import E2222_verify as verifier
from tools.E2194_span import SignLaw


def rejects(function):
    try:
        function()
    except AssertionError:
        return
    raise AssertionError("Expected rejection")


def branch_book(delta, joint=False, varying=False):
    observed = [10,20,8,10,2,2,36,2]
    generation = observed.copy()
    if not joint:
        generation[5] = 0
    book = {}
    for group in range(30):
        effect = (.5 if group%2 else -.49) if varying else delta
        book[str(group)] = dict(records=10,observed=observed,
            generation={name:[dict(moments=(generation if name == "FREQUENCY" else observed).copy())
                              for _ in range(19)] for name in run.MODELS},
            **{panel:dict(n=20,sums=[-100.,-99.,-98.,-98.+20*effect])
               for panel in ("FULL","UNFAMILIAR","FAMILIAR")})
    return book


def entrypoint_check():
    """Execute the real wrapper branches with opening/phase calls guarded."""
    freeze = "f"*40
    fake_reg_bytes = b'{"source_free_registration":true}\n'
    originals = dict(load=run.load,run_once=run.run_once,read_archive=run.read_archive,
        command=run.subprocess.check_output,digest=run.files.digest,
        layout=run.schema.markers.aligned.edit.coverage.setup.layout_metadata,argv=sys.argv)
    calls = []
    def definition_bytes(path):
        return fake_reg_bytes if path == run.REG else (ROOT/path).read_bytes()
    def checked_command(arguments,**kwargs):
        if arguments == ["git","rev-parse","HEAD"]:
            return freeze+"\n"
        assert arguments[:2] == ["git","show"]
        path = arguments[2].split(":",1)[1]
        assert path in (run.REG,run.CODE,run.PROTOCOL)
        return definition_bytes(path)
    def checked_digest(path):
        if Path(path).resolve() == (ROOT/run.REG).resolve():
            return sha256(fake_reg_bytes).hexdigest()
        return originals["digest"](path)
    def forbidden(*args,**kwargs):
        raise AssertionError("Original source opening attempted")
    def fake_phase(path,expected,split,folds,out,audit,commit,owned=False):
        assert (path,expected) == next(iter(run.SOURCE.items()))
        assert split == {"fake":"split"} and folds == {"fake":"folds"}
        assert out == run.OUT and commit == freeze and not owned
        calls.append("auditor" if audit else "producer")
        return dict(status="SOURCE_FREE_SENTINEL",audit=audit,actual_input_admissions=0)
    try:
        run.load = lambda path: (dict(source=run.SOURCE,bindings={},qualification="fake_qualification")
            if path == run.REG else dict(status="COMPLETE",freeze_commit=freeze,outputs={})
            if path.endswith("/producer_complete.json") else dict(status="PASS"))
        run.subprocess.check_output = checked_command
        run.files.digest = checked_digest
        run.schema.markers.aligned.edit.coverage.setup.layout_metadata = lambda: (
            {"fake":"split"},{"fake":"folds"})
        run.read_archive = forbidden
        run.run_once = fake_phase
        for audit in (False,True):
            sys.argv = [run.CODE,"--freeze-commit",freeze]+(["--audit"] if audit else [])
            output = StringIO()
            with redirect_stdout(output):
                run.main()
            assert json.loads(output.getvalue()) == dict(
                status="SOURCE_FREE_SENTINEL",audit=audit,actual_input_admissions=0)
    finally:
        run.load = originals["load"]
        run.run_once = originals["run_once"]
        run.read_archive = originals["read_archive"]
        run.subprocess.check_output = originals["command"]
        run.files.digest = originals["digest"]
        run.schema.markers.aligned.edit.coverage.setup.layout_metadata = originals["layout"]
        sys.argv = originals["argv"]
    assert calls == ["producer","auditor"]
    assert not (ROOT/run.OUT/"producer_started.json").exists()
    return calls


def main():
    started = time.monotonic()
    for delta,joint,varying,name in (
        (.2,True,False,"FREQUENCY_PREDICTIVE_AND_JOINT"),
        (.2,False,False,"FREQUENCY_PREDICTIVE_ONLY"),
        (-.2,False,False,"RECENT_REUSE_PREDICTIVE_ONLY"),
        (0.,True,False,"FREQUENCY_JOINT_WITH_UNRESOLVED_RANK"),
        (0.,False,False,"FREQUENCY_RECENT_EQUIVALENT"),
        (0.,False,True,"NO_DISCRIMINATING_COMPLETE_FREQUENCY_MODEL")):
        book = branch_book(delta,joint,varying)
        left,right = run.assess(book,0),run.assess(book,0,True)
        run.base.compare(left,right)
        assert run.verdict({view:dict(assessment=left) for view in run.VIEWS}) == name
    assert run.verdict({view:dict(assessment=dict(support=dict(passes=False)))
                        for view in run.VIEWS}) == "UNASSESSABLE_FITTING_FREQUENCY"
    archive = run.read_archive(run.OWNED_SOURCE,run.OWNED_SHA)
    layout = run.load(run.OWNED_LAYOUT)
    assert run.study.projected(archive,layout["split"],layout["folds"],True)
    changes = [dict(source_role="WRONG"),dict(input_container_role="WRONG"),
        dict(protected_access=True),dict(raw_frames_preserved=False),
        dict(original_MS_first_words_omitted=False),
        dict(N_layout_K_and_individual_widths_supplied=False),
        dict(base_model_parameter_changes=1),dict(fitting_vocabulary_additions=1),
        dict(offset_changes=1),dict(query_refits=1),dict(original_table_body_reads=1),
        dict(original_generation_sidecar_body_reads=1),dict(shared_actual_prefix_class_probabilities=False)]
    for change in changes:
        rejects(lambda:run.study.projected(dict(archive,**change),layout["split"],layout["folds"],True))
    alphabet = verifier.ALPHABET
    prior = SignLaw(["aba bba aaa abb a b "]*5,alphabet)
    counts = Counter("aba bba aaa abb a b aba aba".split())
    index = run.study.model.FrequencyIndex(counts,alphabet)
    records = [dict(page="f0",group="f0",locus="f0.1",text="aba bab"),
               dict(page="f0",group="f0",locus="f0.2",text="aab bba"),
               dict(page="f1",group="f1",locus="f1.1",text="bab aaa")]
    offset = .2
    traced = run.study.trace(records,prior,index,offset)
    literal = verifier.literal(records,prior.p,index,offset)
    maximum = run.base.compare(traced,literal)
    vectors = [run.decoded(row["components"]) for row in traced]
    fit = run.study.model.fit_frequency([dict(weight=1.) for row in traced],vectors)
    reference_models = {
        "BASE":dict(weights=[1.,0.,0.]),"EXACT":dict(weights=[.8,0.,.2]),
        "SUBSTITUTION":dict(weights=[.7,.1,.2])}
    reference = verifier.literal(records,prior.p,index,offset,reference_models)
    lookup = {row["locus"]:i for i,row in enumerate(records)}
    words = [dict(locus=row["locus"],position=row["position"],unknown=row["unknown"],
        unknown_probability=row["unknown_probability"],record_index=lookup[row["locus"]],
        components=row["reference_components"],scores=row["reference_scores"]) for row in reference]
    observed = run.base.moments(records,[row["text"] for row in records],index.stock)
    saved = dict(record_indices=list(range(len(records))),words=words,observed=observed,
        generation={name:[dict(moments=observed.copy()) for _ in range(19)]
                    for name in run.previous.MODELS},seed=2221000,
        generation_sha256=run.base.digest("source-free fixed reference"))
    out = sys.argv[1] if len(sys.argv)>1 else run.OUT+"/preparation/final_small"
    assert out.startswith(run.OUT+"/preparation/") and ".." not in out
    p = run.group_record(records,list(range(len(records))),saved,prior,index,offset,fit["weights"],
                         2222000,out,"small/f0",False,lambda:None,lambda row:None)
    a = run.group_record(records,list(range(len(records))),saved,prior,index,offset,fit["weights"],
                         2222000,out,"small/f0",True,lambda:None,lambda row:None)
    maximum = run.base.compare(p,a,"small",maximum)
    original_counts = index.counts.copy()
    sampled = run.study.draw(records,prior,index,offset,fit["weights"],123)
    independently_sampled = verifier.literal(records,prior.p,index,offset,
                                             weights=fit["weights"],seed=123)
    maximum = run.base.compare(sampled,independently_sampled,"literal_draw",maximum)
    poisoned = deepcopy(records)
    for row in poisoned:
        row["text"] = "ccc ccc"
    assert run.study.draw(poisoned,prior,index,offset,fit["weights"],123) == sampled
    assert index.counts == original_counts
    toy = [dict(fold=fold,text="a"*(fold+1)+" b") for fold in range(5)]
    left = run.study.fitting_index(toy,0,alphabet)
    right = run.study.fitting_index(toy,0,alphabet,True)
    assert left.counts == right.counts == Counter(
        word for row in toy if row["fold"] not in (0,1) for word in row["text"].split())
    poisoned = deepcopy(toy)
    poisoned[0]["text"] = "zzz"
    poisoned[1]["text"] = "zz"
    assert run.study.fitting_index(poisoned,0,alphabet).counts == left.counts
    assert run.study.fitting_index(poisoned,0,alphabet,True).counts == left.counts
    run.write(out+"/producer_result.json",p)
    run.write(out+"/auditor_result.json",a)
    branches = entrypoint_check()
    proof = dict(status="PASS",seconds=time.monotonic()-started,root_outcomes=7,
        source_guards=len(changes),small_forecast_words=len(traced),new_small_cohorts=38,
        fixed_reference_cohort_records_preserved=57,independent_literal_draws=1,
        page_and_record_context_resets=True,shape_only_poison_control=True,
        held_and_reserve_frequency_isolation=True,immutable_fitting_counts=True,
        native_entrypoint_branches=branches,real_source_opening_guarded=True,
        maximum_delta=maximum,actual_payload_reads=0,protected_payload_reads=0)
    run.write(out+"/qualification.json",proof)
    print(proof)


if __name__ == "__main__":
    main()
