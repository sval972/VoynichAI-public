"""Non-native gates: published Z408 alignment and designed parser/model fixtures."""
from hashlib import sha256
from pathlib import Path
import json,re
from tools.cyclic_capacity import check_order,optimize
from tools.cyclic_capacity_frame import certain_ranges,clean
from tools.three_stock_bounds import units


def controls():
    src=Path("literature/sources/cycle_triplet/Ciphers.java.txt")
    b=src.read_bytes()
    assert sha256(b).hexdigest()=="a81707a21f3caefa98f14fa2f5a4d00f7e88eb0f7bbce7c43cb3223e951aab13"
    text=b.decode()
    cipher=json.loads(re.search(r'new Cipher\("Z408: Zodiac killer.s solved 408 cipher",("(?:\\.|[^"\\])*")',text)[1])
    documented=re.search(r'String Z408_SOLUTION = "([a-z]+)"',text)[1]
    cycle="ZpW+6NE"
    idx=[i for i,c in enumerate(cipher[:390]) if c in cycle]
    assert idx==[i for i,c in enumerate(documented[:390]) if c=="e"]
    seq="".join(cipher[i] for i in idx)
    assert seq[:14]==cycle*2
    wrong=sum(cycle[(cycle.index(a)+1)%7]!=b for a,b in zip(seq,seq[1:]))
    assert wrong>0 and check_order([cipher[:idx[13]+1]],cycle) and check_order([cipher[:390]],cycle) is None
    # Any other order is already ruled out by the first complete turn.
    for cls in ("abcd","abcde","abcdef"):
        spans=[cls*2,cls[2:]+cls+cls[:2]]
        a=optimize(spans);assert a["lower"]==a["upper"]==sum(map(len,spans))
    assert check_order(["xy","yx"],"xy") and not check_order(["xyyx"],"xy")
    assert not check_order(["abc","acb"],"abc") and not check_order(["abc","acb"],"acb")
    assert optimize(["abcabc"]*3)["lower"]==18  # the very same phrase can be copied.
    assert optimize(["a","a"])["upper"]==0 and optimize(["a","a"],True)["lower"]==2
    assert optimize(["aa"],True)["upper"]==0
    assert certain_ranges(["aa","bb","cc","dd","ee"],["aa","x","cc","y","ee"])==[(0,1),(4,5)]
    assert certain_ranges(["a","b"],["a","b"])==[(0,2)]
    mock=dict(line_analysis_eligible=True,line_analysis_exclusions=[],strict_tokens=["a","b"],segments=["a","b"],boundaries=["certain"],inline_annotations=[])
    assert clean(mock)
    for attr,value in [("inline_annotations",["!unverified"]),("line_analysis_exclusions",["linked_fragment"]),("boundaries",["uncertain"])]:
        assert not clean({**mock,attr:value})
    assert units("ckh",True)=="K" and units("c",True)+units("kh",True)!="K"
    return dict(exposed_positions=390,excluded_tail=18,known_E_occurrences=len(seq),
                strict_first_two_cycles=True,full_E_successor_violations=wrong,full_E_successor_comparisons=len(seq)-1)

if __name__=="__main__": print(controls())
