"""Source-free decision, selection and fresh-hurdle algebra checks."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys
from random import Random

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2229 as run
from tools.qualify_reused_recall import trace_kernel
from tools.qualify_recall_decomposition import flat_prior
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import ReuseKernel


def entrypoints():
    freeze, encoded = "f"*40, b'{"source_free":true}\n'
    original = (run.load,run.run_once,run.read_archive,run.files.digest,
                run.subprocess.check_output,sys.argv)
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
    def phase(sources,out,audit,received,owned=False):
        assert sources == run.SOURCE and out == run.OUT and received == freeze and not owned
        calls.append("auditor" if audit else "producer")
        return dict(status="SOURCE_FREE_SENTINEL",audit=audit)
    try:
        run.load,run.run_once,run.read_archive = load,phase,forbidden
        run.files.digest,run.subprocess.check_output = digest,command
        for audit in (False,True):
            sys.argv = [run.CODE,"--freeze-commit",freeze]+(["--audit"] if audit else [])
            output = StringIO()
            with redirect_stdout(output):
                run.main()
            assert json.loads(output.getvalue()) == dict(status="SOURCE_FREE_SENTINEL",audit=audit)
    finally:
        run.load,run.run_once,run.read_archive,run.files.digest,run.subprocess.check_output,sys.argv = original
    return calls


def main():
    frames = {"invented"+str(i):[dict(fold=i%5)] for i in range(40)}
    chosen = run.study.selected_pages(frames)
    assert len(chosen) == len(set(chosen)) == 20
    assert all(sum(frames[p][0]["fold"] == f for p in chosen) == 4 for f in range(5))
    assert run.study.selected_pages(dict(reversed(list(frames.items())))) == chosen
    def forms(actual, mean, low, high, passes, ready=True):
        return {f:dict(assessment=dict(support=dict(passes=ready),generation=dict(
            HURDLE_FRESH=dict(tests=dict(DISTINCT_PAIR=dict(
                actual=actual,mean=mean,range=[low,high],passes=passes)))))) for f in run.study.FORMS}
    states = [forms(.02,.01,.008,.014,False),forms(.01,.011,.008,.014,True),
              forms(.01,.02,.015,.025,False),forms(.02,.01,.008,.014,False,False)]
    expected = ["READABLE_NEAR_RELATIVE_DEFICIT_RECURS","READABLE_NEAR_RELATIVES_ENCLOSED_WITHIN_MARGIN",
                "MIXED_OR_OTHER_READABLE_NEAR_RELATIVE_FAILURE","UNASSESSABLE_READABLE_GENERATION"]
    assert [run.study.verdict(state) for state in states] == expected
    mixed = deepcopy(states[0])
    mixed["dipl"] = states[1]["dipl"]
    assert run.study.verdict(mixed) == expected[2]
    prior = flat_prior(np.array([.8,.19,1e-14,.01-1e-14]))
    maximum, cases, paired_samples, adapter_pairs = 0., 0, 0, 0
    for stock in (set(),{"a"},{"a","b","c"}):
        for history in ([],[("a",True)],[("a",True),("b",True)]):
            for audit in (False,True):
                rows,memory,fit = trace_kernel(prior,stock,history,1,audit)
                fresh = FactoredVocabularyKernel(rows,fit["compiled"],1,audit)
                kernel = ReuseKernel(fresh,memory,fit["index"],audit,include_substitutions=False)
                for offset in (-2.,0.,2.):
                    law = run.study.reference.study.hurdle.HurdleKernel(kernel,offset,(-1.,1.),
                                                                       (.5,.25,.25),audit)
                    rival = run.study.reference.study.hurdle.HurdleKernel(kernel,offset,(-1.,1.),
                                                                         (.98,.01,.01),audit)
                    assert all(abs(law.log_probability(w)-rival.log_probability(w)) < 1e-12 for w in "abc")
                    faster = run.study.FreshHurdleKernel(kernel,offset,(-1.,1.),(.5,.25,.25),audit)
                    for seed in range(40):
                        assert law.draw(Random(seed)) == faster.draw(Random(seed))
                        paired_samples += 1
                    pool = law.parts(0)[0] if np.isfinite(fresh.log_known) else frozenset()
                    if fresh.group:
                        keep = [i for i,w in enumerate(fresh.group["words"]) if w not in pool]
                        if keep:
                            quick = fresh.known_logs[keep]
                            slow = np.array([fresh.log_probability(fresh.group["words"][i],stock,0.) for i in keep])
                            q = np.exp(quick-quick.max()); q /= q.sum()
                            old = np.exp(slow-slow.max()); old /= old.sum()
                            maximum = max(maximum,float(np.max(abs(q-old))))
                            assert np.max(abs(q-old)) < 1e-12
                    full_fit = dict(fit,light_index=fit["index"],vocabulary_offset=offset,
                                    substitution_weights=(.5,.25,.25))
                    records = [dict(page="invented",locus="1",text="a b c"),
                               dict(page="invented",locus="2",text="b c a")]
                    for model in run.study.MODELS:
                        for seed in (17,18):
                            original_draw = run.study.reference.study.draw(records,full_fit,(-1.,1.),
                                                fit["index"],model,seed,audit)
                            changed_draw = run.study.draw(records,full_fit,(-1.,1.),model,seed,audit)
                            assert original_draw == changed_draw
                            adapter_pairs += 1
                    total = sum(np.exp(law.log_probability(word)) for word in "abc")
                    maximum = max(maximum,abs(total-1))
                    assert abs(total-1) < 1e-9
                    cases += 1
    moments = [10,40,10,60,5,10,144,6]
    cells = {"page"+str(i):dict(records=10,observed=list(moments),
        generation={model:[dict(moments=list(moments)) for _ in range(19)] for model in run.study.MODELS},
        FULL=dict(n=40,sums=[-100.,-99.]),UNFAMILIAR=dict(n=10,sums=[-40.,-39.]),
        FAMILIAR=dict(n=30,sums=[-60.,-60.])) for i in range(20)}
    assessed = run.study.assessment(cells,0)
    assert assessed["support"]["passes"] and all(row["joint"] for row in assessed["generation"].values())
    weak = deepcopy(cells)
    for key in list(weak)[1:]:
        weak[key]["observed"][5] = 0
    assert not run.study.assessment(weak,0)["support"]["passes"]
    separated = deepcopy(cells)
    for cell in separated.values():
        for cohort in cell["generation"]["HURDLE_FRESH"]:
            cohort["moments"][5] = 0
    separated_assessment = run.study.assessment(separated,0)
    assert run.study.verdict({form:dict(assessment=separated_assessment) for form in run.study.FORMS}) == expected[0]
    print(json.dumps(dict(status="PASS",selection_events=20,balanced_folds=5,outcome_cases=5,
        finite_law_cases=cases,paired_sampler_samples=paired_samples,full_adapter_pairs=adapter_pairs,unused_weight_invariance_cases=cases,actual_assessment_challenges=3,maximum_delta=maximum,native_entrypoint_branches=entrypoints(),
        actual_source_admissions=0)))


if __name__ == "__main__":
    main()
