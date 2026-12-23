"""Rehearse the frozen statistic on invented records of unequal sheet sizes."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256

from itertools import product
from tools.terminal_sign_measure_r02 import SIGNS, specificity, centered_terms, cutoff95, opening_index, support


def test_all_wrong_panels_and_omissions_against_literal_weighted_means():
    offers={"p.1":[3,6], "p.3":[1], "q.1":[4,6,8]}
    sheets={"p.1":"P","p.3":"P","q.1":"Q"}
    def row(loc, ending, gains):
        return {"end":ending,"sheet":sheets[loc],"actual":(0,1),"wrong":{
            str(n):((1,1) if g==0 else (0,1)) for n,g in zip(offers[loc],gains,strict=True)}}
    ev={"IT":{"p.1":row("p.1","y",[0,1]),"p.3":row("p.3","m",[1]),"q.1":row("q.1","m",[0,0,1])},
        "ZL":{"p.1":row("p.1","y",[1,0]),"p.3":row("p.3","y",[0]),"q.1":row("q.1","m",[1,0,0])}}
    def calc(view, choices, sign, keep):
        values=[]
        for sheet in keep:
            gains=[]
            for loc,e in ev[view].items():
                if e["sheet"]!=sheet:
                    continue
                xs=[int(e["wrong"][str(n)]==(0,1)) for n in offers[loc]]
                opts=[1,*xs]
                idx=0 if choices is None else choices[loc]
                real=opts[idx]
                gains.append((real-Fraction(sum(opts)-real,len(xs))) if e["end"]==sign else 0)
            values.append(Fraction(sum(gains),len(gains)))
        return sum(values)/len(values)
    def search(choices):
        return {s:min(calc(w,choices,s,["P","Q"]) for w in ev) for s in SIGNS}
    result=specificity(ev,offers)
    actual=search(None)
    assert Fraction(result["joint"])==max(actual.values()) and result["chosen"]=="m"
    null=Counter()
    for panel in range(999):
        positions={}
        for loc,opts in offers.items():
            raw=sha256(("E2387|%d|%s|0"%(panel,loc)).encode()).digest()
            i=int.from_bytes(raw,"big")
            assert i < (2**256//(1+len(opts)))*(1+len(opts))
            positions[loc]=i%(1+len(opts))
        null[max(search(positions).values())]+=1
    assert null=={Fraction(n,result["denominator"]):v for n,v in result["null_histogram"].items()}
    assert all(Fraction(result["omissions"][omit][w])==calc(w,None,"m",[keep])
               for omit,keep in (("P","Q"),("Q","P")) for w in ev)


def test_singleton_cutoff_and_rejection():
    assert centered_terms([1,0],7)==[7,-7]
    assert centered_terms([0,1],7)==[-7,7]
    assert cutoff95(list(reversed(range(1,1000))))==950
    observed=[]
    class Draw:
        def __init__(self,b):
            observed.append(b)
        def digest(self):
            return (2**256-1 if len(observed)==1 else 5).to_bytes(32,"big")
    assert opening_index(0,"f104r.14",3,digest=Draw)==2
    assert observed==[b"E2387|0|f104r.14|0",b"E2387|0|f104r.14|1"]


def singleton_cases(bits):
    offers={}
    events={}
    for i,b in enumerate(bits):
        loc=f"example.{i}"
        offers[loc]=[22]
        events[loc]={"sheet":f"S{i}","end":"y","actual":[0,b],"wrong":{"22":[0,1-b]}}
    return offers,events


def test_full_enumeration_at_five_exchangeable_singleton_sheets():
    # Fixed 2^5 physically labelled configurations; enumerated, no optional seeds.
    count=0
    for bits in product((0,1),repeat=5):
        offers,events=singleton_cases(bits)
        r=specificity({"IT":events,"ZL":events},offers,primary=True)
        count+=r["positive"]
    assert count==1  # 1/32; exact for this fixture and the frozen 999 draws.


def test_failed_omission_and_disagreeing_signs():
    offers,events=singleton_cases([1]*8)
    for i,record in enumerate(events.values()):
        record["sheet"]="control" if i==0 else "others"
    events["example.0"]["actual"]=[0,0]
    res=specificity({"IT":events,"ZL":events},offers,primary=True)
    assert Fraction(res["joint"])>Fraction(res["null_95"])
    assert res["omissions"]["others"]["IT"]=="0" and not res["positive"]
    assert res["contributing"]["ZL"]=={"endings":7,"sheets":1}
    other={k:dict(v,end="m") for k,v in events.items()}
    assert specificity({"IT":events,"ZL":other},offers,primary=True)["joint"]=="0"
    assert "positive" not in specificity({"IT":events},offers)


def test_unchanged_dictionary_support():
    stock={("ch",):{"outside"},("c","h"):{"query"},("c","y","h"):{"query","outside"}}
    assert support(stock,"query",("c","y"),("h",))==(1,0)
    stock["c","h"].add("outside")
    assert support(stock,"query",("c","y"),("h",))==(1,1)
