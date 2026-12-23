from fractions import Fraction

from tools.anonymous_saga import HIDDEN, WIDTH, pattern
from tools.saga_lexicon import forecast, leaf
from tools.saga_lexicon_audit import verify
from tools.saga_lexicon_gate import metrics, score
from tools.menota_headwords import entity_table, normalize
from tools.saga_lexicon_audit import audit_table, audited_lemma


def test_exact_entity_decoding_agrees_with_xml_declarations():
    assert entity_table()==audit_table()
    for raw,wanted in [("«oslashacute»","ǿ"),("«aeligacute»","ǽ"),("«Oogon»","ǫ")]:
        assert normalize(raw)==audited_lemma(raw)==wanted


def test_signature_masks_all_three_anchors_and_missing_ids():
    words = list(range(1,WIDTH+1))
    for i in HIDDEN:
        words[i] = words[0]
    words[2] = words[0]
    words[3] = words[4] = 0
    assert pattern(words)=={2}


def test_seed_verso_is_excluded_and_first_eligible_target_is_kept():
    records = [(i+1,str(i+1)) for i in range(WIDTH)]
    seeds = [dict(page="1r",start=0,donor_page="8r",donor_start=0)]
    held = [(1,None)]*WIDTH
    rows = forecast({"1r":records,"1v":held,"2r":held,"2v":held},{"8r":records},seeds,set())
    assert rows==[dict(identity=1,page="2r",index=0,group="2",prediction="1")]
    assert leaf("2v")=="2"


def test_exact_swap_and_missing_override():
    rows = [dict(identity=i,group=str(g),prediction=i,truth=i) for i in (1,2,3) for g in (1,2)]
    assert metrics(rows)==[1,Fraction(1,3),0]
    assert verify(rows,score(rows))=="support"
    rows[0]["truth"]=None
    assert verify(rows,score(rows))=="unassessable"
