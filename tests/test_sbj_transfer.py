from fractions import Fraction
import pytest

from tools.sbj_calibration import eligible_panel, similarity
from tools.sbj_gap_panel import exact_boundaries, comparison_cases, panel
from tools.sbj_transfer_audit import longest, load_panel


def test_unique_boundary_and_duplicated_adjacency():
    assert exact_boundaries([1,2,3,4],[(1,2),(3,4)])==(0,2,4)
    with pytest.raises(ValueError):
        exact_boundaries([1,2,1,2],[(1,2)])


def test_final_search_position_is_inclusive_only_at_twenty():
    x="."*18+"xyz"+"."*15
    for i,expected in ((20,3),(21,0)):
        y="."*i+"xyz"+"."*(33-i)
        assert similarity(x,y)==longest(x,y)==expected


def test_known_gap_reconstructions_and_case_counts_match():
    groups,forbidden=panel()
    assert (groups,forbidden)==load_panel()
    cases=comparison_cases(groups,forbidden)
    assert len(cases)==24 and len({row[4] for row,refs in cases})==16


def test_false_positive_overall_can_fail_leaf_guard():
    vals={i:Fraction(k,4) for i,k in enumerate([4,4,4,4,1])}
    total,_,support=eligible_panel(vals)
    assert total>Fraction(2,3) and not support
