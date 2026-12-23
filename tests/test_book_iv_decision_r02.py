from types import SimpleNamespace
from experiments.E2388_r02.decision import overlap_flags,grade_trial,adjudicate


def test_overlapping_offsets_and_other_witness_preserved():
    a=SimpleNamespace(witness="BNF774",address="PS/1",body="aaaa")
    p=(a.witness,a.address,0)
    assert overlap_flags("aaa",("x","y"),[],[a],p)["library_elsewhere"]
    assert not overlap_flags("aaaa",("x","y"),[],[a],p)["library_elsewhere"]
    b=SimpleNamespace(witness="BNF765",address="PS/1",body=a.body)
    assert overlap_flags("aaaa",("0aaaa1","y"),["aaaa"],[a,b],p)==dict(
        in_virgil=True,in_aquinas=False,in_fit=True,library_elsewhere=True)


def test_wrong_letter_correct_address_is_false_even_when_contaminated():
    r=dict(letters=list("abc"),address="GEN/1",location=None,work="GEN",prefix_length=3,candidates=2,word_spans=[])
    t=dict(truth="abd",address=r["address"],location=["GEN","GEN/1",1],flags=dict(in_fit=True),kind="present",spans=[])
    d=dict(accepted=True,independently_readable=[True]*3,unmapped_future=False)
    score=grade_trial(r,d,t)
    assert score["false_accepted"] and score["wrong_forecast_on_accepted_address"] and not score["clean_opportunity"]
    scores={m:{"a":score} for m in ("fitted","oracle","prefix_only")}
    out=adjudicate(scores)
    assert out["insufficient_support"] and not out["advance"] and out["shared_false"]==["a"]
    t.update(kind="absent",truth="abc")
    assert grade_trial(r,d,t)["false_accepted"]
