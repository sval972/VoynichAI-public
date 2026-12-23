"""Source-free dynamic normalization, root decisions, role barriers and native dispatch."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
from itertools import product
from math import exp, fsum, log
from pathlib import Path
from random import Random
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2232 as run
from tools import E2232_verify as verifier
from tools import qualify_page_vocabulary_profiles as finite

study = run.study


def dispatch():
    freeze,encoded = "f"*40,b'{"source_free":true}\n'
    original = (run.load,run.run_once,run.read_archive,run.files.digest,run.subprocess.check_output,sys.argv,run.layout)
    calls = []
    def command(args,**kwargs):
        if args == ["git","rev-parse","HEAD"]:
            return freeze+"\n"
        assert args[:2] == ["git","show"]
        path = args[2].split(":",1)[1]
        return encoded if path == run.REG else (ROOT/path).read_bytes()
    def digest(path):
        if Path(path).resolve() == (ROOT/run.REG).resolve():
            return sha256(encoded).hexdigest()
        assert Path(path).resolve() not in {(ROOT/p).resolve() for p in run.SOURCE}
        return original[3](path)
    def forbidden(*args,**kwargs):
        raise AssertionError("Actual source admission attempted")
    def load(path):
        if path == run.REG:
            return dict(sources=run.SOURCE,bindings={},qualification="invented_qualification")
        if path.endswith("/producer_complete.json"):
            return dict(status="COMPLETE",freeze_commit=freeze,outputs={})
        assert path == "invented_qualification"
        return dict(status="PASS")
    def phase(sources,split,folds,out,audit,received,owned=False):
        assert sources == run.SOURCE and out == run.OUT and received == freeze and not owned
        assert split == {"invented":True} and folds == {"invented":0}
        calls.append("auditor" if audit else "producer")
        return dict(status="SOURCE_FREE_SENTINEL",audit=audit)
    try:
        run.load,run.run_once,run.read_archive = load,phase,forbidden
        run.files.digest,run.subprocess.check_output = digest,command
        run.layout = lambda owned:({"invented":True},{"invented":0})
        for audit in (False,True):
            sys.argv = [run.CODE,"--freeze-commit",freeze]+(["--audit"] if audit else [])
            output = StringIO()
            with redirect_stdout(output):
                run.main()
            assert json.loads(output.getvalue()) == dict(status="SOURCE_FREE_SENTINEL",audit=audit)
    finally:
        run.load,run.run_once,run.read_archive,run.files.digest,run.subprocess.check_output,sys.argv,run.layout = original
    return calls


def dynamic():
    alphabet = ("a","b"," ")
    training = [dict(page="x",group="X",text="aa aa ab"),dict(page="y",group="Y",text="ba ba ab")]
    index = study.profiles.ProfileIndex(training)
    prior = study.FactoredPrior([r["text"]+" " for r in training],alphabet)
    compiled = study.compile_stock(index.stock,alphabet)
    universe = ("aa","ab","ba","bb")
    maximum,identity_cases,sums = 0.,0,{}
    alpha,offset = .65,-.4
    for mode in study.GEN_MODELS:
        masses = []
        for sequence in product(universe,repeat=4):
            rows = study.FactoredWordRows(prior)
            filter = study.profiles.ProfileFilter(index,alpha,mode)
            component = np.zeros(len(index.pages))
            direct = total = 0.
            for i,word in enumerate(sequence):
                if i%2 == 0:
                    rows.reset_context()
                    filter.begin_record()
                    if mode == "RECORD":
                        component[:] = 0.
                if mode == "WORD_RESET":
                    component[:] = 0.
                fresh = study.FactoredVocabularyKernel(rows,compiled,2)
                base = fresh.log_probability(word,index.stock,offset)
                score = filter.log_probability(fresh,word,offset)
                if word not in index.stock:
                    assert score == base
                    direct += base
                    identity_cases += 1
                else:
                    _,normalizer = fresh.adjusted(offset)
                    class_log = fresh.log_known-normalizer
                    emissions = filter.emissions(word,base-class_log)
                    before = study.profiles.log_sum(index.log_prior+component)
                    component += emissions
                    after = study.profiles.log_sum(index.log_prior+component)
                    direct += class_log+after-before
                total += score
                rows.observe_word(word)
            maximum = max(maximum,abs(total-direct))
            masses.append(exp(total))
        sums[mode] = fsum(masses)
        assert abs(sums[mode]-1) < 1e-11
    # Independent dense prefix arithmetic, including actual unknown-word identity.
    frames = [dict(page="q",group="Q",fold=0,locus="q.1",text="aa bb ab",start=0,source_word_indices=[1,2,3]),
              dict(page="q",group="Q",fold=0,locus="q.2",text="ba aa",start=9,source_word_indices=[1,2])]
    definition = dict(prior=prior.p.tolist(),stock=sorted(index.stock),vocabulary_offset=offset)
    fit = dict(prior=prior,index=index,stock=index.stock,compiled=compiled,vocabulary_offset=offset)
    expected = verifier.prefix_forecasts(frames,definition,index.export(),alpha,alphabet,lambda:None)
    maximum = max(maximum,run.compare(study.forecast(frames,fit,alpha),expected)[0])
    for mode in study.GEN_MODELS:
        p = study.draw(frames,fit,alpha,mode,2232001)
        a = study.draw(frames,fit,alpha,mode,2232001,True)
        assert p == a
    # Width512 with absent fitting stock is a full-support unfamiliar law.
    rows = study.FactoredWordRows(prior)
    fresh = study.FactoredVocabularyKernel(rows,compiled,512)
    scores = [study.profiles.ProfileFilter(index,alpha,m).log_probability(fresh,"a"*512,offset)
              for m in study.GEN_MODELS]
    assert all(np.isfinite(scores)) and len(set(scores)) == 1
    return dict(normalized_sequences=768,normalizers=sums,unknown_identity_cases=identity_cases,
                maximum_delta=maximum,coupled_draw_modes=3,extreme_width=512)


def root_cases():
    def views(status,joint=True,others="POSITIVE",passes=True):
        return {view:dict(assessment=dict(support=dict(passes=passes),
            forecasts={panel:dict(passes=True,tests={name:dict(status=(status if name == "PAGE_RECORD" else others))
                for name,_,_ in study.CONTRASTS}) for panel in ("FULL","UNFAMILIAR")},
            generation={m:dict(joint=joint) for m in study.ALL_GEN})) for view in study.VIEWS}
    cases = [(views("POSITIVE"),"PAGE_PREDICTIVE_AND_CONDITIONAL_JOINT"),
             (views("POSITIVE",False),"PAGE_PREDICTIVE_ONLY"),
             (views("NEGATIVE"),"RECORD_PREDICTIVE_AND_CONDITIONAL_JOINT"),
             (views("NEGATIVE",False),"RECORD_PREDICTIVE_ONLY"),
             (views("EQUIVALENT"),"PERSISTENCE_WITHIN_PRACTICAL_BAND"),
             (views("OPEN"),"OPEN_OR_MIXED_VOCABULARY_STATE"),
             (views("POSITIVE",passes=False),"UNASSESSABLE_VOCABULARY_STATE")]
    for data,expected in cases:
        assert study.verdict(data) == expected
    return len(cases)


def barriers():
    archives = [run.read_archive(path,sha,64*1024**2) for path,sha in run.OWNED_SOURCE.items()]
    split,folds = run.layout(True)
    changes = [
        lambda a,m,s,f:a.update(protected_access=True),
        lambda a,m,s,f:a.update(source_role="VAL"),
        lambda a,m,s,f:m["original_models"].update(protected_data_in_model_definitions=True),
        lambda a,m,s,f:s[a["views"]["ZL_EVA"]["frames"][0]["group"]].update(split="val"),
        lambda a,m,s,f:a["views"]["ZL_EVA"]["frames"][0].update(source_word_indices=[0]),
        lambda a,m,s,f:a["views"]["ZL_EVA"]["frames"][0].update(fold=99),
        lambda a,m,s,f:f.update({a["views"]["ZL_EVA"]["frames"][0]["group"]:99}),
        lambda a,m,s,f:m["original_models"]["views"]["ZL_EVA"]["0"].update(stock=[])]
    for change in changes:
        a,m,s,f = deepcopy((archives[0],archives[1],split,folds))
        change(a,m,s,f)
        try:
            study.projected(a,m,s,f,False,True,lambda:None)
        except AssertionError:
            continue
        raise AssertionError("Role/fold/source mutation accepted")
    return len(changes)


def main():
    started = time.monotonic()
    proof = dict(status="PASS",finite=finite.run(),dynamic=dynamic(),root_cases=root_cases(),
                 barrier_cases=barriers(),native_entrypoint_branches=dispatch(),actual_source_admissions=0)
    probe = run.OUT+"/preparation/small/serialization_probe.json.gz"
    run.write(probe,dict(invented=True,numeric=proof["dynamic"]["normalizers"]),True)
    digest = run.files.digest(ROOT/probe)
    assert run.read_archive(probe,digest,1024**2)["invented"] is True
    try:
        run.write(probe,{"replacement":True},True)
    except FileExistsError:
        pass
    else:
        raise AssertionError("Exclusive writer accepted overwrite")
    proof.update(seconds=time.monotonic()-started,exclusive_writer_and_json_roundtrip=True)
    run.write("results/preparation/20261120_vocab_state/full_qualification.json",proof)
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
