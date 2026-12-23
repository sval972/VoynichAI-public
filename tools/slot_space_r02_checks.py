"""Offline, target-free r02 rehearsal and fail-closed mutations."""
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
import string

from tools.slot_space_allocation import commitment,verify
from tools.slot_space_models import convert,slot_reader
from tools.slot_space_study import assess
from tools.slot_space_reporting import supplement
from tools.slot_space_independent import METHODS,read,summarize
from tools.slot_space_agreement import check,number


def rejects(fn,*args):
    try:
        fn(*args)
    except (AssertionError,ValueError,KeyError):
        return
    raise AssertionError("injected fault went undetected")


def allocation():
    # Equal-count loci, each with a fourth unused word.
    sheet=(2,3)
    panels={l:dict(always=[4,6,8],optional=[],never=[1,2,3,5,7,9,10]) for l in ("L","M")}
    roster={l:{"raw":{w:[4,6,8] for w in ("IT","ZL")}} for l in panels}
    widths={l:{w:[4,2,2,3] for w in ("IT","ZL")} for l in panels}
    sheets=dict.fromkeys(panels,sheet)
    selected={sheet:[(4,("L",0,1),("L",1,2)),(4,("M",0,1),("M",1,2))]}
    a=dict(lines=2,sheets=1,pairs=2,pairs_per_sheet_sorted=[2],
           raw_opportunities=dict(words=8,spaces=6),address_commitment=commitment(selected))
    verify(panels,roster,widths,sheets,selected,a)
    bad=deepcopy(widths)
    bad["M"]["ZL"][3]=4
    rejects(verify,panels,roster,bad,sheets,selected,a)
    rejects(verify,panels,roster,widths,sheets,{sheet:selected[sheet][::-1]},a)
    rejects(verify,panels,roster,widths,sheets,{sheet:[(4,("M",0,1),("L",1,2)),(4,("L",0,1),("M",1,2))]},a)
    rejects(verify,panels,{"L":roster["L"]},widths,sheets,selected,a)


def parser():
    alphabet=["sh","cth","cfh","cph","ckh","ii","iii","eee","ee","ch",*string.ascii_lowercase]
    samples=["".join(t) for t in product(alphabet,repeat=2)]+["qodyqody","ceeeiii","qody"]
    for text in samples:
        p,a,o=read(text)
        assert (p,a)==slot_reader(text) and o==convert(text)[1]
    return len(samples)


def records(rows):
    # Mirror saved JSON for the producer. The audit's tuple-valued calls stay in memory.
    a=dict(rows=rows,report=assess(rows),extra=supplement(rows),runtime={})
    r,e=summarize(rows)
    b=dict(rows=deepcopy(rows),report=r,extra=e,runtime={})
    return json.loads(json.dumps(a)),b


def fixture():
    rows=[]
    for s in range(10):
        for i in range(40):
            gold=2 if i%2 else 0
            slot=2 if gold or i==0 else None
            calls={m:(float(40-i),3 if i%5 else None) for m in METHODS}
            rows.append(dict(sheet=str(s),locus="toy"+str(s),index=i,gold=gold,slot=slot,
                         alternatives=[2,3] if gold else [],cross=False,known=i%3==0,
                         input_id=sha256(str(i//2).encode()).hexdigest(),**calls))
    a,b=records(rows)
    check(a,b)
    assert a["report"]["status"]=="advance"
    a9,b9=records(rows[40:])
    check(a9,b9)
    assert b9["report"]["status"]=="insufficient"
    bad=deepcopy(b)
    bad["extra"]["omissions"]["1"]["curves"]["EDGE"]["false_insertions"]+=1
    rejects(check,a,bad)
    bad=deepcopy(b)
    bad["report"]["parser"]["exact_cut"]-=1
    rejects(check,a,bad)
    bad=deepcopy(b)
    bad["rows"][1]["SPELL"]=(39.,None)
    rejects(check,a,bad)
    local=deepcopy(rows[:4])
    local[0]["EDGE"]=(10.,1)
    local[1]["EDGE"]=(10.+2e-10,1)
    x,y=records(local)
    # Compare against summaries independently recalculated from each perturbed path.
    benign=deepcopy(local)
    benign[0]["EDGE"]=(10.+1e-11,1)
    _,y=records(benign)
    check(x,y)
    for val in (10.+2e-10,10.+3e-10):
        benign[0]["EDGE"]=(val,1)
        _,y=records(benign)
        rejects(check,x,y)
    bad=deepcopy(b)
    bad["rows"][0],bad["rows"][1]=bad["rows"][1],bad["rows"][0]
    rejects(check,a,bad)
    number(None,None)
    for pair in ((None,0.),(0.,1e-300),(float("nan"),float("nan")),(float("inf"),float("inf"))):
        rejects(number,*pair)
    return len(rows)


if __name__=="__main__":
    allocation()
    print(parser(),"invented parser comparisons;",fixture(),"synthetic rows; defects rejected")
