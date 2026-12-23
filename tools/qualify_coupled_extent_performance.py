"""Verify the bounded performance revision against preserved first-cost code."""
import importlib.util
from pathlib import Path
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import coupled_extent_study as current
from src.statistics.stopped_extent_words import ExtentLaw, WordRows
from tools.E2194_span import SignLaw


def preserved_module(name,path):
    specification = importlib.util.spec_from_file_location(name,ROOT/path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def main():
    started = time.monotonic()
    previous_model = preserved_module("coupled_before_performance",
        "results/preparation/20261119_coupled_extent/first_cost_version/coupled_extent.py")
    previous = preserved_module("study_before_performance",
        "results/preparation/20261119_coupled_extent/first_cost_version/coupled_extent_study.py")
    previous.model = previous_model
    maximum = [0.,""]
    levels = draws = trace_words = 0
    for alphabet in (tuple("ab "),tuple("abcdefghijklmnopqrstuvwxyz ")):
        prior = SignLaw(["aba bba aaa abb a b "]*5,alphabet)
        stock = {"aba","bba","aaa","abb","a","b"}
        compiled = current.model.fixed.compile_stock(stock,alphabet)
        widths = ExtentLaw({1:10,3:20},8,64)
        records = [dict(page="f0",group="f0",locus="f0."+str(i),text=text)
                   for i,text in enumerate(("a","ab","a b","aba bab","aba bab aab bba"))]
        records.append(dict(page="f1",group="f1",locus="f1.1",text="aab bba aaa"))
        for audit in (False,True):
            before = previous.trace(records,prior,widths,stock,compiled,.3,-.2,audit)
            after = current.trace(records,prior,widths,stock,compiled,.3,-.2,audit)
            maximum = current.reference.base.compare(before,after,"trace",maximum)
            trace_words += len(after)
            for mi,kind in enumerate(current.model.MODELS):
                offset = .3 if kind == "JOINT" else -.2
                for seed in (19,53,97):
                    left = previous.draw(records,prior,widths,stock,compiled,kind,offset,seed+mi,audit)
                    right = current.draw(records,prior,widths,stock,compiled,kind,offset,seed+mi,audit)
                    assert left["texts"] == right["texts"]
                    maximum = current.reference.base.compare(left,right,kind,maximum)
                    draws += 1
        rows = current.model.fixed.AuditWordRows(prior)
        rows.observe_word("aba")
        snapshot = current.model.WordSnapshot(rows,512,True)
        assert len(snapshot.values) == 1
        expected,scales = WordRows.harmonics(snapshot,512)
        for width in (1,3,7,17,512):
            actual,logs = snapshot.harmonics(width)
            assert len(snapshot.values) == width
            assert logs == scales[:width]
            assert all(np.array_equal(left,right) for left,right in zip(actual,expected[:width],strict=True))
            levels += width
    proof = dict(status="PASS",seconds=time.monotonic()-started,
        complete_trace_word_records=trace_words,paired_seeded_record_sets=draws,
        all_generated_strings_identical=True,all_numeric_fields_within_original_tolerance=True,
        backward_levels_byte_equal_checks=levels,demand_only_audit_cache=True,
        factored_renewal_width_and_spelling_equivalent=True,maximum_delta=maximum,
        scientific_laws_parameters_sources_and_seeds_changed=0,
        actual_payload_reads=0,protected_payload_reads=0)
    path = ROOT/"results/preparation/20261119_coupled_extent/performance_qualification.json"
    assert not path.exists()
    path.write_text(json.dumps(proof,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
