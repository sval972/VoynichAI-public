"""Exhaustively qualify the support relation and its conditional class ceiling."""
from collections import Counter
from itertools import combinations_with_replacement,product
from math import fsum,log2
from pathlib import Path
import json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import unit_edit_support as model
from src.statistics.page_edit_support import edit_distance
from src.corpus.atomic_units import UnitMap

OUT=ROOT/"results/preparation/20261119_unit_edit_support"

def outputs(word,units):
    result={word}
    for start in range(len(word)+1):
        for replacement in units:
            result.add(word[:start]+replacement+word[start:])
        for removed in units:
            if word.startswith(removed,start):
                tail=word[start+len(removed):]
                result.add(word[:start]+tail)
                for replacement in units:
                    result.add(word[:start]+replacement+tail)
    return result

def main():
    started=time.monotonic()
    words=["".join(p) for n in range(1,5) for p in product("ab",repeat=n)]
    short=[w for w in words if len(w)<=3]
    palettes=({"a","b","aa","bb"},{"a","b","ab","ba","aaa"})
    pair_checks=generated=bank_checks=0
    for palette in palettes:
        for donor in words:
            explicit=outputs(donor,palette)
            targets=set(words)|explicit
            index=model.UnitEditIndex([donor],palette)
            for target in targets:
                expected=target in explicit
                assert model.one_unit_pair(donor,target,palette)==expected
                assert (index.donor(target) is not None)==expected
                pair_checks+=1
            generated+=len(explicit)
        for size in range(1,4):
            for bank in combinations_with_replacement(short,size):
                index=model.UnitEditIndex(bank,palette)
                for excluded in (False,True):
                    actual={w:index.donor(w,excluded) for w in short}
                    assert actual==model.direct_donors(bank,short,palette,excluded)
                    bank_checks+=1
    # A one-unit edit can cross the boundaries of both canonical encodings.
    text="##BIT STA1 Eva-\n#=~\n<(comment)>\n#(comment) \nA1 aa\nB1 bb\nA2 a\nB2 b\n"
    mapping=UnitMap(text)
    donor=mapping.encode("aaaa")[0];target=mapping.encode("abba")[0]
    assert edit_distance(donor,target)>1 and edit_distance("aaaa","abba")==2
    assert model.UnitEditIndex(["aaaa"],{"a","b","aa","bb"}).donor("abba")=="aaaa"
    assert model.UnitEditIndex(["aaaa"],{"a","b"}).donor("abba") is None
    duplicate=model.UnitEditIndex(["aaaa","aaaa"],{"a","aa"})
    assert duplicate.donor("aaaa",True)=="aaaa"
    assert model.UnitEditIndex(["aaaa"],{"a","aa"}).donor("aaaa",True) is None
    assert model.one_unit_pair("aaaa","ba",{"a","aaa","b"})
    # Proper finite kernels with a common supplied head and two unsupported events.
    palette={"x","a","b","c","aa","bb","cc"}
    assert all(not model.one_unit_pair("xcccc",w,palette) for w in ("xaaaa","xbbbb"))
    row=(.3,.3,.4);local=(.45,.15,.4);copy=(0.,0.,1.)
    normalized_checks=0
    for rate in (0.,.1,.5,.9,1.):
        mixed=[(1-rate)*a+rate*b for a,b in zip(row,copy)]
        assert abs(fsum(mixed)-1)<1e-15 and all(mixed[j]<=row[j] for j in (0,1))
        normalized_checks+=1
    logs=[log2(local[j]/row[j]) for j in (0,1)]
    under_local=.75*logs[0]+.25*logs[1]
    under_row=.5*logs[0]+.5*logs[1]
    assert under_local>.02 and under_row<-.02
    OUT.mkdir(parents=True,exist_ok=False)
    result=dict(status="PASS",explicit_pair_checks=pair_checks,enumerated_outputs=generated,
        multiset_target_exclusion_checks=bank_checks,noncanonical_preimages_required=True,
        normalized_class_ceiling_cases=normalized_checks,
        opposed_conditional_gain_under_local=under_local,opposed_conditional_gain_under_row=under_row,
        source_payload_reads=0,protected_payload_reads=0,seconds=time.monotonic()-started)
    (OUT/"qualification.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(json.dumps(result))

if __name__=="__main__":main()
