from tools.terminal_sign_measure import bounds, specificity, support, wrong_index


def test_sheet_exclusion_and_no_compound_reparse():
    stock={("c","h"):{"mate"},("ch",):{"other"},("c","y","h"):{"other","mate"}}
    assert support(stock,"mate",("c","y"),("h",))==(1,0)
    stock["c","h"].add("third")
    assert support(stock,"mate",("c","y"),("h",))==(1,1)
    assert support(stock,"mate",("c",),("h",))==(1,0)


def test_matched_physical_choice_and_common_sign():
    locs={"a":[2,4],"b":[3]}
    def event(sheet,sign,wrongs):
        return dict(sheet=sheet,end=sign,removable=True,actual=(0,1),wrong={str(n):(0,0) for n in wrongs})
    it={k:event(k,"y",nums) for k,nums in locs.items()}
    zl={k:event(k,"m",nums) for k,nums in locs.items()}
    assert not specificity({"IT":it,"ZL":zl},locs,19)["positive"]
    assert specificity({"IT":it,"ZL":it},locs,19)["positive"]
    it["a"]["actual"]=(1,1)
    assert bounds(it,locs)["by_sign"]["y"]["both"]==1
    assert bounds(it,locs)["maximum"]==2
    assert all(wrong_index(i,"b",1)==0 for i in range(9))
