from tools.carrier_root_target import decision, score_panels
from tools.carrier_root_target_audit import segment, verify_cert


def test_both_parsers_and_omissions_on_an_invented_roster():
    leaves={"a":["cth","ochy","cc","cc"],"b":["ocy","shai","chch","ckhch"]}
    result=score_panels(leaves)
    for omitted in ("full","a","b"):
        words={w for g,group in leaves.items() if g!=omitted for w in group}
        for rep in ("literal","compound"):
            tokens=sum(len(bank) for g,bank in leaves.items() if g!=omitted)
            verify_cert({segment(w,rep=="compound") for w in words},result[omitted+"/"+rep],tokens)
    assert decision(result)=="STRUCTURALLY COMPATIBLE"


def test_full_pass_with_failed_omission_is_unresolved():
    excluded={"exceeds":True,"minimum":210}
    panel={"full/literal":excluded,"full/compound":excluded,"a/literal":{"exceeds":False,"minimum":197}}
    assert decision(panel)=="UNRESOLVED"
    assert decision({**panel,"a/literal":excluded})=="EXCLUDED"


def test_error_budget_counts_repetitions_and_rounds_up():
    panels=score_panels({"a":["ckh"]*50,"b":["sh"]})
    assert panels["full/compound"]["error_budget"]==2
    assert panels["b/compound"]["error_budget"]==1
    assert panels["full/literal"]["tokens"]==51
