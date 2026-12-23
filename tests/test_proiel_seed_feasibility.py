"""Anonymous seed signatures and actor-independent geometry checks on invented records."""
from itertools import permutations
from tools.proiel_seed_feasibility import matcher, derangement


def test_presence_and_ambiguity():
    x = [["a", "b", "a"], ["b"]]
    assert matcher(x, [["z", "t"], ["z"]], ["z", "t", "u"]) == {1: 2}
    assert matcher(x, [["z", "t", "u"], ["z"]], ["z", "t", "u"]) == {1: 1, 2: 1}
    assert matcher(x, [["z"], ["z"]], ["z", "t", "u"]) == {0: 1, 1: 1}


def test_matched_wrong_assignments_against_exhaustion():
    for features in [((2, 0), (3, 1)), ((3, 2), (3, 2), (8, 0), (4, 3))]:
        options = []
        for p in permutations(range(len(features))):
            if all(i != j for i, j in enumerate(p)):
                cost = sum(abs(a-b) for i,j in enumerate(p) for a,b in zip(features[i],features[j]))
                options.append((cost,p))
        assert derangement(features) == min(options)[1]
