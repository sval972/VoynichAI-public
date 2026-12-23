"""Source-free page learning, global fitting, N-only generation and old-offset checks."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import coupled_extent_study as study
from tools import vocabulary_calibration as conditional
from tools.E2194_span import SignLaw
from src.statistics.stopped_extent_words import ExtentLaw

ALPHABET = tuple("abcdefghijklmnopqrstuvwxyz ")


def main():
    started = time.monotonic()
    prior = SignLaw(["aba bba aaa abb a b "]*5,ALPHABET)
    stock = {"aba","bba","aaa","abb","a","b"}
    compiled = study.model.fixed.compile_stock(stock,ALPHABET)
    widths = ExtentLaw({1:10,3:20},8,64)
    records = [dict(group="g"+str(group),page="f"+str(group),locus="f"+str(group)+"."+str(line),
                    text="aba bab aab bba aaa abb")
               for group in range(6) for line in range(6)]
    left = study.reserve_offset(records,prior,widths,stock,compiled)
    right = study.reserve_offset(records,prior,widths,stock,compiled,True)
    maximum = study.reference.base.compare(left,right)
    assert left["status"] == "FINITE_OFFSET" and left["support"]["passes"]
    assert left["current_target_width_supplied_to_global_events"] is False
    original = conditional.reserve_offset(records,prior,stock,compiled)
    assert original["status"] == "FINITE_OFFSET"
    assert abs(left["conditional_offset_identity_check"]["offset"]-original["offset"]) < 1e-10
    traced = study.trace(records[:3],prior,widths,stock,compiled,left["offset"],original["offset"])
    audited = study.trace(records[:3],prior,widths,stock,compiled,left["offset"],original["offset"],True)
    maximum = study.reference.base.compare(traced,audited,"traced",maximum)
    poisoned = deepcopy(records[:3])
    for row in poisoned:
        row["text"] = "a"*len(row["text"])
    original_counts = [len(row["text"].split(" ")) for row in records[:3]]
    assert original_counts != [len(row["text"].split(" ")) for row in poisoned]
    for index,kind in enumerate(study.model.MODELS):
        offset = left["offset"] if kind == "JOINT" else original["offset"]
        sampled = study.draw(records[:3],prior,widths,stock,compiled,kind,offset,43+index)
        changed = study.draw(poisoned,prior,widths,stock,compiled,kind,offset,43+index)
        audit = study.draw(records[:3],prior,widths,stock,compiled,kind,offset,43+index,True)
        assert sampled == changed
        maximum = study.reference.base.compare(sampled,audit,kind,maximum)
        assert all(len(text)==len(row["text"]) for text,row in zip(sampled["texts"],records[:3],strict=True))
    # At a new record's initial prefix, changing target width/count leaves class features fixed.
    first = study.reserve_offset([dict(group="g",page="f",locus="f.1",text="a bbb")],
                                 prior,widths,stock,compiled)
    second = study.reserve_offset([dict(group="g",page="f",locus="f.1",text="aaaaa")],
                                  prior,widths,stock,compiled)
    assert first["before_width_events"][0][:2] == second["before_width_events"][0][:2]
    # The shared kernel also agrees with the old fixed-width kernel after page learning.
    rows = study.model.fixed.WordRows(prior)
    auditor = study.model.fixed.AuditWordRows(prior)
    for word in ("aba","abb","bba"):
        rows.observe_word(word)
        auditor.observe_word(word)
    family = study.model.ExtentFamily(rows,stock,compiled,7,widths)
    checked = study.model.ExtentFamily(auditor,stock,compiled,7,widths,True)
    for width in family.allowed:
        old = study.model.fixed.WordKernel(rows,compiled,width)
        assert abs(old.normalizer-family.kernel(width).normalizer) < 1e-10
    for word in ("aba","bab","a"):
        for kind in study.model.MODELS:
            value = family.log_probability(word,kind,.3)
            check = checked.log_probability(word,kind,.3)
            assert abs(value-check) < 1e-10
            maximum[0] = max(maximum[0],abs(value-check))
    proof = dict(status="PASS",seconds=time.monotonic()-started,
        reserve_words=216,reserve_groups=6,global_offset=left["offset"],
        conditional_offset=original["offset"],conditional_old_offset_identity=True,
        trace_words=len(traced),N_only_poison_all_models=True,
        poisoned_counts_and_individual_widths_changed=True,
        initial_global_class_features_target_width_independent=True,
        learned_page_counts_and_noninitial_contexts_checked=True,
        maximum_delta=maximum,actual_payload_reads=0,protected_payload_reads=0)
    out = ROOT/"results/preparation/20261119_coupled_extent"
    path = out/"study_qualification.json"
    assert not path.exists()
    path.write_text(json.dumps(proof,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
