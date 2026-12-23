from itertools import permutations
from src.statistics.line_ending_alternation import poem_windows, study, native


def test_pairing_and_local_inventory():
    words=("boot","face","root","lace")
    a=study({"x":[words]},True)
    assert a["observed"]["rates"]["suffix"]==[0,1,0] and a["ceiling"]==0
    b=study({"x":[("boot","root","face","lace")]},True)
    assert b["observed"]["rates"]["suffix"]==[1,0,0]
    c=study({"x":list(permutations(words))},True)
    assert c["observed"]["gaps"]["alternate"]==[0,0]
    assert study({"x":[("and",)*4]},True)["observed"]["rates"]["suffix"]==[0,0,0]


def test_small_historical_parser():
    header="Shakespeare's Sonnets\n*** START OF THE PROJECT GUTENBERG EBOOK ***\nI\n"
    body="\n".join("Something "+w+"." for w in ("boot","face","root","lace")*3+("not","lot"))
    a,s,x=poem_windows((header+body+"\nII\nShort.\n*** END OF THE PROJECT GUTENBERG EBOOK ***").encode())
    assert len(a["I"])==3 and len(s["I"])==9 and x=={"II":1}


def test_crossing_unknowns_mask_and_paragraphs():
    rows=[]
    split={"f11":dict(split="train",pages=["f11r"])}
    for v in ("ZL","IT"):
        for i in range(1,11):
            word="enda" if i%2 else "endo"
            rows.append(dict(folio_group="f11",page="f11r",split="train",source_id=v,locus_number=i,
                locus_id=f"f11r.{i}",locus_type="P0",source_line_start=i,alphabet="Eva-",invalid_locus=False,line_analysis_exclusions=[],
                locator="+",flags=[],segments=[word],boundaries=[],strict_tokens=[word],effective_variables={},
                inline_annotations=["$"] if i==5 else []))
    r=native(rows,split)
    assert [k[-1] for k in r["AGREE"]]==[4,5,9,10]
    assert r["AGREE"]==r["ZL"]==r["IT"]
