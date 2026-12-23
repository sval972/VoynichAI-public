import pytest
from tools.check_label_role_support import summarize


def test_both_roles_must_cooccur_on_same_page_and_separate_groups():
    split = {g:{"split":"train","pages":[g+"r",g+"v"]} for g in "abc"}
    rows = {"rows":8,"plain_single":4}
    counts = {p:{"ZL|Lc":rows,"ZL|Lf":rows} for p in ["ar","br","cr"]}
    assert summarize(counts,split,"ZL",True)["eligible"]
    counts["cv"] = {"ZL|Lf":counts["cr"].pop("ZL|Lf")}
    result = summarize(counts,split,"ZL",True)
    assert result["plain_single"]["pairs"]==8 and not result["eligible"]
    split["a"]["split"]="val"
    with pytest.raises(AssertionError):
        summarize(counts,split,"ZL",False)
