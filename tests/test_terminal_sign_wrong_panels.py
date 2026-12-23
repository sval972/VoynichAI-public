"""Rehearse the frozen statistic on invented records of unequal sheet sizes."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256

from tools.terminal_sign_measure import SIGNS, specificity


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
                real=1 if choices is None else xs[choices[loc]]
                gains.append((real-Fraction(sum(xs),len(xs))) if e["end"]==sign else 0)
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
            assert i < (2**256//len(opts))*len(opts)
            positions[loc]=i%len(opts)
        null[max(search(positions).values())]+=1
    assert null=={Fraction(n,result["denominator"]):v for n,v in result["null_histogram"].items()}
    assert all(Fraction(result["omissions"][omit][w])==calc(w,None,"m",[keep])
               for omit,keep in (("P","Q"),("Q","P")) for w in ev)
