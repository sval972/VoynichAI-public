from collections import Counter
from itertools import permutations, product
from math import factorial
from tools.f58_echo_opportunity import near_perfect_count, null_histogram
from tools.paired_edges import directions, injection, score
from tools.paired_edges_revision import final_decision


def test_matching_optimum_and_masks():
    for n in range(1,6):
        for lhs in product("ab",repeat=n):
            for rhs in product("xy",repeat=n):
                exact = max(sum(key[a]==b for a,b in zip(lhs,rhs))
                            for p in permutations("xy") for key in [dict(zip("ab",p))])
                assert injection(lhs,rhs)==exact
    observed = directions(["a",None,"b","a"],["x","x","y","z"])
    assert observed["reverse"] == score(["a","b","a"],["z","x","x"])


def test_conditional_tail_agrees_with_all_distinct_arrangements():
    left = "aabbbcc"
    right = "xxxyyyz"
    counts = Counter()
    for ending in set(permutations(right)):
        first = {}
        hits = 0
        for a,b in zip(left,ending):
            if a in first:
                hits += first[a]==b
            first.setdefault(a,b)
        counts[hits] += 1
    for miss in (0,1):
        assert near_perfect_count((2,3,2),(3,3,1),miss)==sum(n for h,n in counts.items() if h>=4-miss)
    distribution = null_histogram((1,2,2,4,4),(2,2,4,5))
    assert sum(distribution.values())==540540 and sum(distribution[i] for i in (7,8))==56


def test_three_way_decision_includes_unavailable_positions_and_context():
    def panel(maximum,qualifies):
        return {"n":13,"best":maximum,"qualifies":qualifies}
    no = {"forward":panel(8,False),"reverse":panel(9,False)}
    yes = {"forward":panel(12,True),"reverse":panel(9,False)}
    primary = {"0":no,"1":no,"-1":no}
    detail = {"0":{"forward":{"interleaved":5}}}
    can_veto = {"forward":{"opportunity":{"joint":1}}}
    def combine(first,context):
        return final_decision(first,context,detail,can_veto)
    assert combine(primary,no) == "NEAR-EXACT PAIRED EDGES EXCLUDED AT TESTED OFFSETS"
    primary["0"] = yes
    assert combine(primary,no) == "ORDERED ECHO SUPPORTED ON THIS BLOCK"
    assert combine(primary,yes) == "UNRESOLVED"
    primary["1"] = yes
    assert combine(primary,no) == "UNRESOLVED"
    primary["0"] = {"forward":panel(10,False),"reverse":panel(9,False)}
    assert combine(primary,no) == "UNRESOLVED"


def test_r02_full_producer_and_independent_audit_on_invented_paragraphs(tmp_path,monkeypatch):
    import json
    import sqlite3
    from tools import paired_edges_target as producer, paired_edges_target_audit as auditor
    dbpath=tmp_path/"fiction.db"
    manifest=tmp_path/"fiction.json"
    manifest.write_text(json.dumps({"f58":{"split":"train","pages":["f58r"]}}))
    output=tmp_path/"target.json"
    with sqlite3.connect(dbpath) as db:
        db.execute("CREATE TABLE loci(folio_group,split,page,locus_type,source_id,record_json)")
        for first,openings,closings,unknown in (
                (26,"abcdabcdababx","efghefghefefe",{8,10,15}),
                (1,"abcdefgabcdef","abcdeabcdeabc",{3,7})):
            positions=iter(zip(openings,closings,strict=True))
            for i in range(1,len(openings)+len(unknown)+1):
                a,b=("a","d") if i in unknown else next(positions)
                for witness in ("IT","ZL"):
                    row=dict(locus_number=first+i-1,segments=[a if witness=="IT" or i not in unknown else "?",b],
                             invalid_locus=False,effective_variables={"H":"3"})
                    db.execute("INSERT INTO loci VALUES ('f58','train','f58r','P0',?,?)",
                               (witness,json.dumps(row)))
    for module in (producer,auditor):
        monkeypatch.setattr(module,"DATABASE",dbpath)
        monkeypatch.setattr(module,"MANIFEST",manifest)
        monkeypatch.setattr(module,"OUT",output)
        monkeypatch.setattr(module,"release",lambda:"fixture")
    producer.main()
    auditor.audit()
