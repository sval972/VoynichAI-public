"""Invented exact-count, mixture, within-cell and missing-support challenges."""
from copy import deepcopy
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import pair_class_accounting as study


def counts(cells):
    return dict(records=10,words=300,unfamiliar=50,all_pairs=1000,same_width_pairs=1000,
                near_pairs=sum(row[1] for row in cells.values()),cells=cells)


def book(observed, generated):
    return {"invented"+str(i):dict(observed=counts(deepcopy(observed)),
        generation={model:[counts(deepcopy(generated)) for _ in range(19)] for model in study.MODELS})
        for i in range(20)}


def main():
    expected = dict(records=2,words=7,unfamiliar=2,all_pairs=11,same_width_pairs=7,near_pairs=6,
                    cells={"2_0":[4,3],"2_1":[3,3]})
    assert study.pair_counts(["aa aa ab ac abc","aa ab"],{"aa","ab"}) == expected
    assert study.pair_counts(["aa aa ab ac abc","aa ab"],{"aa","ab"},True) == expected
    worlds = (
        (book({"2_0":[800,16],"2_2":[200,0]},{"2_0":[200,4],"2_2":[800,0]}),"EQUIVALENT",0.),
        (book({"2_0":[200,20],"2_2":[800,0]},{"2_0":[200,4],"2_2":[800,0]}),"POSITIVE",.016),
        (book({"2_0":[200,4],"2_2":[800,0]},{"2_0":[200,20],"2_2":[800,0]}),"NEGATIVE",-.016),
        (book({"2_0":[1000,20]},{"2_2":[1000,0]}),"OPEN",None))
    maximum = 0.
    statuses = []
    for data,status,residual in worlds:
        indices = study.draw_indices(20,2230999)
        outputs = [study.infer(data,"HURDLE_FRESH",indices,audit) for audit in (False,True)]
        assert [row["status"] for row in outputs] == [status,status]
        statuses.append(status)
        for row in outputs:
            point = row["point"]
            if residual is not None:
                assert max(abs(value-residual) for value in point["residual"]) < 1e-12
            else:
                assert abs(point["unidentified_mass"]-1.) < 1e-12
                assert point["residual"][0] < 0 < point["residual"][1]
            maximum = max(maximum,abs(point["residual"][0]+point["mixture"][1]-point["raw_gap"]),
                          abs(point["residual"][1]+point["mixture"][0]-point["raw_gap"]))
        maximum = max(maximum,*(abs(a-b) for a,b in zip(outputs[0]["range"],outputs[1]["range"],strict=True)))
    roots = []
    for status in ("POSITIVE","NEGATIVE","EQUIVALENT","OPEN","UNASSESSABLE"):
        views = {view:dict(assessment=dict(HURDLE_FRESH=dict(status=status))) for view in study.VIEWS}
        roots.append(study.verdict(views))
    assert roots == ["CLASS_WIDTH_COMPOSITION_INSUFFICIENT","CLASS_WIDTH_COMPOSITION_OVERCORRECTS",
                     "RESIDUAL_WITHIN_PRACTICAL_BAND","OPEN_OR_MIXED_CLASS_WIDTH_STANDARDIZATION",
                     "UNASSESSABLE_PAIR_COMPOSITION"]
    sparse = {k:v for i,(k,v) in enumerate(worlds[0][0].items()) if i<19}
    assert study.infer(sparse,"HURDLE_FRESH",study.draw_indices(19,1))["status"] == "UNASSESSABLE"
    print(json.dumps(dict(status="PASS",exact_count_paths=2,planted_worlds=4,outcome_branches=5,
                         producer_and_scalar_auditor=True,missing_cell_bounds=True,
                         conservation_maximum_delta=maximum,actual_source_admissions=0)))


if __name__ == "__main__":
    main()
