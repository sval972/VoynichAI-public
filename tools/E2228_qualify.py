"""Qualify long/rare events, guards, outcome branches and native dispatch."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from random import Random
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2228 as run
from tools.qualify_reused_recall import trace_kernel
from tools.qualify_recall_decomposition import flat_prior
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import ReuseKernel


def rejects(action):
    try:
        action()
    except (AssertionError, ValueError):
        return
    raise AssertionError("Expected guard refusal")


def entrypoints():
    freeze = "f"*40
    encoded = b'{"source_free":true}\n'
    original = (run.load, run.run_once, run.read_archive, run.files.digest,
                run.subprocess.check_output, sys.argv)
    calls = []
    def command(arguments, **kwargs):
        if arguments == ["git","rev-parse","HEAD"]:
            return freeze+"\n"
        assert arguments[:2] == ["git","show"]
        path = arguments[2].split(":",1)[1]
        return encoded if path == run.REG else (ROOT/path).read_bytes()
    def digest(path):
        if Path(path).resolve() == (ROOT/run.REG).resolve():
            return sha256(encoded).hexdigest()
        assert Path(path).resolve() not in {(ROOT/p).resolve() for p in run.SOURCE}
        return original[3](path)
    def forbidden(*args, **kwargs):
        raise AssertionError("Actual input admission attempted")
    def phase(sources, split, folds, out, audit, received, owned=False):
        assert sources == run.SOURCE and out == run.OUT and received == freeze and not owned
        calls.append("auditor" if audit else "producer")
        return dict(status="SOURCE_FREE_SENTINEL", audit=audit)
    def load(path):
        if path == run.REG:
            return dict(sources=run.SOURCE, bindings={}, qualification="invented_qualification")
        if path.endswith("/producer_complete.json"):
            return dict(status="COMPLETE", freeze_commit=freeze, outputs={})
        assert path == "invented_qualification"
        return dict(status="PASS")
    try:
        run.load, run.run_once, run.read_archive = load, phase, forbidden
        run.files.digest, run.subprocess.check_output = digest, command
        for audit in (False, True):
            sys.argv = [run.CODE,"--freeze-commit",freeze]+(["--audit"] if audit else [])
            output = StringIO()
            with redirect_stdout(output):
                run.main()
            assert json.loads(output.getvalue()) == dict(status="SOURCE_FREE_SENTINEL", audit=audit)
    finally:
        run.load, run.run_once, run.read_archive, run.files.digest, run.subprocess.check_output, sys.argv = original
    return calls


def branch_state(primary="POSITIVE", full="POSITIVE", ready=True, joint=True):
    return {view:dict(assessment=dict(
        support=dict(passes=ready),
        forecasts=dict(FULL=dict(passes=ready, tests=dict(HURDLE_SUB_BASE=dict(status=full))),
                       UNFAMILIAR=dict(passes=ready, tests=dict(HURDLE_SUB_SUB=dict(status=primary)))),
        generation=dict(HURDLE_SUBSTITUTION_IDENTITY=dict(joint=joint))))
        for view in run.study.VIEWS}


def main():
    started = time.monotonic()
    maximum = 0.
    rare = flat_prior(np.array([.8,.19,1e-14,.01-1e-14]))
    cases = (({"a","c"}, [("a",True)]),
             (set(), [("a",True),("b",True)]),
             ({"a","b"}, [("a",True),("b",True)]))
    for stock, history in cases:
        models = []
        for audit in (False, True):
            rows,memory,fit = trace_kernel(rare,stock,history,1,audit)
            kernel = ReuseKernel(FactoredVocabularyKernel(rows,fit["compiled"],1,audit),
                                 memory,fit["index"],audit)
            models.append(run.study.hurdle.HurdleKernel(kernel,.2,(-2.,1.),(.6,.2,.2),audit))
        for edited in (False, True):
            values = [[np.exp(model.log_probability(word,edited)) for word in "abc"] for model in models]
            maximum = max(maximum, *(abs(sum(row)-1) for row in values),
                          max(abs(a-b) for a,b in zip(*values,strict=True)))
    wide = flat_prior(np.array([1-2e-12,1e-12,1e-12]))
    models = []
    for audit in (False, True):
        rows,memory,fit = trace_kernel(wide,{"a"*512},[("b"*512,False)],512,audit)
        kernel = ReuseKernel(FactoredVocabularyKernel(rows,fit["compiled"],512,audit),
                             memory,fit["index"],audit)
        models.append(run.study.hurdle.HurdleKernel(kernel,25.,(.3,-.4),(.6,.2,.2),audit))
    for word in ("a"*512,"b"*512,"b"+"a"*511):
        for edited in (False, True):
            scores = [model.log_probability(word,edited) for model in models]
            maximum = max(maximum,abs(scores[0]-scores[1]))
    previous = run.study.hurdle.MAX_ATTEMPTS
    try:
        run.study.hurdle.MAX_ATTEMPTS = 0
        for edited in (False, True):
            rngs = [Random(612512),Random(612512)]
            for _ in range(2):
                values = [model.draw(rng,edited) for model,rng in zip(models,rngs,strict=True)]
                assert values[0] == values[1] and len(values[0]) == 512
    finally:
        run.study.hurdle.MAX_ATTEMPTS = previous
    outcomes = []
    for kwargs,expected in (
        ({}, "UNFAMILIAR_REPAIR_PREDICTIVE_AND_CONDITIONAL_JOINT"),
        (dict(joint=False), "UNFAMILIAR_REPAIR_PREDICTIVE_ONLY"),
        (dict(full="OPEN"), "UNFAMILIAR_REPAIR_FULL_BASE_GAIN_OPEN_OR_LOSS"),
        (dict(primary="NEGATIVE"), "EVENT_REFACTORING_WORSE_UNFAMILIAR"),
        (dict(primary="EQUIVALENT"), "EVENT_REFACTORING_WITHIN_UNFAMILIAR_MARGIN"),
        (dict(primary="OPEN"), "OPEN_OR_MIXED_EVENT_REFACTORING"),
        (dict(ready=False), "UNASSESSABLE_RETURN_HURDLE")):
        assert run.study.verdict(branch_state(**kwargs)) == expected
        outcomes.append(expected)
    metadata,tables = [run.read_archive(path,digest,64*1024**2)
                       for path,digest in run.OWNED_SOURCE.items()]
    layout = run.load(run.OWNED_LAYOUT)
    guards = 0
    for key,value in (("protected_access",True),("source_role","WRONG"),
                      ("original_MS_first_words_omitted",False)):
        old = metadata["native"][key]
        metadata["native"][key] = value
        rejects(lambda: run.study.projected(metadata,tables,layout["split"],layout["folds"],False,True))
        metadata["native"][key] = old
        guards += 1
    bad_split = {group:dict(row,split="validation") for group,row in layout["split"].items()}
    rejects(lambda:run.study.projected(metadata,tables,bad_split,layout["folds"],False,True))
    guards += 1
    bad_folds = {group:(fold+1)%5 for group,fold in layout["folds"].items()}
    rejects(lambda:run.study.projected(metadata,tables,layout["split"],bad_folds,False,True))
    guards += 1
    assert maximum < 1e-8
    source = run.study.parameters.custody.setup.prior.owned_source
    result = dict(status="PASS", actual_native_admissions=0, actual_protected_admissions=0,
                  rare_class_partitions=6, width512=True, forced_long_word_exact_fallback=True,
                  outcome_branches=outcomes, guards=guards,
                  native_entrypoint_branches=entrypoints(), maximum_delta=maximum,
                  split_metadata=source.SPLIT, fold_metadata=source.FOLDS,
                  seconds=time.monotonic()-started)
    run.write(run.OUT+"/preparation/small/qualification.json",result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
