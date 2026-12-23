from tools.workshop_table_calibration import labels_and_lengths, perturb, summarize


def test_strict_threshold_requires_exclusion_after_every_omission():
    groups = (["a"]*10 + ["b"]*10 + ["c"]*10 + ["d"]*10)
    states = ["intact"]*40
    assert summarize(groups, states)["decision"] == "compatible"
    states[0] = states[10] = states[20] = "incompatible"
    assert summarize(groups, states)["decision"] == "excluded"
    states[20] = "one word excused"
    assert summarize(groups, states)["decision"] == "unresolved"
    sizes = ["a"]*10 + ["b"]*10 + ["c"]*20 + ["d"]*20
    decisions = ["intact"]*60
    decisions[0] = decisions[10] = decisions[20] = "incompatible"
    result = summarize(sizes, decisions)
    assert result["omissions"]["c"]["margin20"] == 0
    assert result["decision"] == "unresolved"


def test_geometry_and_perturbation():
    groups, sizes = labels_and_lengths()
    assert len(set(groups)) == 9 and sorted(set(sizes)) == list(range(4,14))
    altered, damaged = next(perturb([["sh", "ee", "ckh", "a"]], 2))
    assert len(altered) == len(damaged) and all(altered)
    assert sum(a != b for a,b in zip(altered, damaged)) == 1
    assert "?" in damaged
