from tools.lunar_station_order import compatible_pairs, evaluate, normalized, panels, sources, three_disjoint


def test_rare_feature_counts_labels_once():
    graph = compatible_pairs(["abababa", "abc", "abd", "abe", "uvw"])
    assert graph[0][1]
    graph = compatible_pairs(["abababa", "abc", "abd", "abe", "abz"])
    assert not graph[0][1]


def test_alignment_recovers_rotated_and_reflected_reference():
    raw,_ = sources()["qutayba"]
    graph = compatible_pairs([normalized(word) for word in raw])
    for ring in (list(range(7,28))+list(range(7)), list(reversed(range(28)))):
        result = evaluate(graph,ring)
        assert result["qualifies"]
        direction = 1 if ring[1] > ring[0] else -1
        assert result["bearings"] == [[ring.index(0),direction]]


def test_wrong_controls_preserve_cluster_and_reject_shared_hub():
    assert not three_disjoint([(0,1),(0,2),(0,3)])
    assert three_disjoint([(0,1),(2,3),(4,5)])
    for name,ring in panels(2):
        assert sorted(ring) == list(range(28))
        if name != "true":
            assert ring[21:] == list(range(21,28))
