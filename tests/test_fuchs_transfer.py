"""Invented arms and anonymized tokens only."""
from copy import deepcopy
from tools.fuchs_transfer import attachments, grade, predict


def case():
    group = {"art":{"A":"q","B":"v"},
             "lex":{"A":[[3,4]],"B":[[4,4]]},
             "words":{"q":{"u":[7,2],"y":[3,4],"i":[6,2]},"v":{"e":[7,2],"p":[4,4],"j":[6,5]},
                      "z":{"c":[7,2],"s":[3,4],"l":[6,2]}}}
    key = {"picture":{"A":{"status":"identified","id":"q"},"B":{"status":"identified","id":"v"}},
           "terms":{"q":{"A":["y"],"B":[]},"v":{"A":[],"B":["p"]},"z":{"A":["s"],"B":[]}}}
    return group, key


def test_controls():
    g,k = case()
    assert attachments({"a":{"q":9,"v":9},"b":{"q":2,"v":10}}) == {"a":None,"b":"v"}
    assert attachments({"a":{"q":9},"b":{"q":9}}) == {"a":None,"b":None}
    assert attachments({"a":{}}) == {"a":None}
    groups = {str(i):deepcopy(g) for i in range(7)}
    keys = {str(i):deepcopy(k) for i in range(7)}
    groups["5"]["art"]["B"] = None
    groups["6"]["words"]["q"]["y"] = [6]
    keys["6"]["terms"]["q"]["A"] = []
    def evaluate():
        return grade(groups,{i:predict(v) for i,v in groups.items()},keys)
    scored = evaluate()
    assert scored["whole"]["combined"] == 5 and scored["advance"]
    assert scored["groups"]["6"]["combined"]["arms"]["A"] == "abstain"
    assert scored["groups"]["0"]["swapped_art_correct"] == 0
    # Right term on the wrong identified picture, and a picture error even
    # in the absence of a released word, are material.
    groups["1"]["art"]["A"] = "z"
    assert not evaluate()["advance"] and evaluate()["wrong_joint"] == 1
    groups["1"]["words"]["z"]["s"] = None
    assert not evaluate()["advance"] and evaluate()["wrong_art"] == 1
    groups["1"] = deepcopy(g)
    keys["1"]["picture"]["A"] = {"status":"unknown"}
    assert evaluate()["groups"]["1"]["combined"]["arms"]["A"] == "unknown"
    keys["1"]["picture"]["A"] = {"status":"absent"}
    assert evaluate()["wrong_joint"] == 1
    keys["1"] = deepcopy(k)
    for grp in groups.values():
        grp["words"].pop("z")
    assert not evaluate()["advance"]  # no gain over no-image


if __name__ == "__main__":
    test_controls()
