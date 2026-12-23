from collections import Counter
import json
import pytest

from src.statistics import dictionary_transport as transport
from tools import run_dictionary_transport as runner
from tools import all_fit_near_scope as scope


def test_charged_chain_against_known_weights():
    graph = Counter({("a","aa"):4, ("aa","aaa"):3, ("aaa","aaaa"):5})
    mapping = dict(a="aa",aa="aa",aaa="aaaa",aaaa="aaaa")
    for audit in (False,True):
        result = transport.measure(graph,mapping,audit)
        assert (result["lower"],result["total"],result["covered"],result["paths"]) == (3,12,9,1)


def test_noninterfering_star_and_independent_path_walk():
    graph = Counter({("a","ba"):3,("a","ab"):4,("a","ac"):1})
    assert transport.measure(graph,{"ba":"a","ab":"a","ac":"a"},False)["covered"] == 8
    edges = sorted([*graph,("b","ba"),("b","ab"),("b","bc")])
    assert transport.independent_paths(edges) == transport.families.path_triples(edges)


def test_joint_strictness_and_frozen_identity_default():
    assert transport.classify([dict(lower=10,total=100,covered=89)]) == "UNRESOLVED_DICTIONARY_TRANSPORT"
    assert transport.classify([dict(lower=10,total=100,covered=90)]) == "FROZEN_DICTIONARY_CONSTRUCTIBLE"
    assert transport.classify([dict(lower=11,total=100,covered=85)]) == "TRANSPORTED_NINETY_PERCENT_EXCLUSION"
    result = transport.measure(Counter({("a","aa"):2}),{},True)
    assert result["covered"] == result["both_listed"] == result["lower"] == 0


def test_no_shared_support_no_scores():
    views = scope.VIEWS
    data = {v:[dict(page="inventr",group="invent",locus="inventr."+v,text="a aa aaa")] for v in views}
    for audit in (False,True):
        result = transport.assess(views,data,["invent"],{v:{} for v in views},audit)
        assert result["cases"] == {} and result["outcome"].startswith("UNASSESSABLE")
        assert all(x["unmatched"]==1 for x in result["support"].values())


@pytest.mark.parametrize("audit",[False,True])
def test_outside_scope_refused_before_decoding_bad_body(audit):
    blob = b'{"source_index":1,"locus":"zzr.1","index":1,"page":"zzr","group":"zz","base":INVALID'
    with pytest.raises((ValueError,AssertionError)) as caught:
        scope.project_records(blob,dict(groups=["xx"],pages=["xxr"]),{},audit)
    assert not isinstance(caught.value,json.JSONDecodeError)


def test_mapping_refuses_substitutions_and_chained_images():
    for bad in [dict(ab="ac"),dict(a="aa",aa="aaa")]:
        with pytest.raises(AssertionError):
            runner.validate_maps(dict(role="FROZEN_TRAIN_CANONICAL_MAPS",unlisted="IDENTITY",
                                      maps={v:bad for v in scope.VIEWS}))
