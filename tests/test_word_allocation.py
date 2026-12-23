import json
from collections import Counter
from math import exp
from pathlib import Path

from tools.check_word_allocation import oracle
from src.statistics import word_allocation as study


def test_assignment_differences_and_reversal():
    records=[("p",("paax","pax","pax")),("p",("pbbx","pbx","pbx"))]
    orig=oracle(records)
    assert study.geometry(records,False)[0]==study.geometry(records,True)[0]==orig
    assert any(key[0][1:]==(4,2,2) for key in orig)
    assert study.geometry([(p,tuple(reversed(w))) for p,w in records],True)[1]==study.geometry(records,False)[1]


def test_predictions_and_expected_residual():
    key=(2,3,1,2,1)
    fit=[(0,0),(.5,0),(0,1),(0,1)]
    result=study.score(Counter({key:1}),fit)
    for i,energy in enumerate([0,1,1,3]):
        for j,stat in enumerate(key[:4]):
            assert abs(result["residual_sum"][i][j]-stat/(1+exp(energy)))<1e-12
    flipped=tuple(-x for x in key)
    rev=study.score(Counter({flipped:1}),fit)
    assert abs(2**(result["score_sum"][3]-1)+2**(rev["score_sum"][3]-1)-1)<1e-12


def test_planted_decisions():
    file=Path("results/preparation/20261123_word_allocation/revised/teachers.json")
    outcomes=json.loads(file.read_bytes())
    for j in range(2):
        assert outcomes[f"{j}-diffuse"]["2-3"][0]=="GAIN"
        assert outcomes[f"{j}-family"]["2-3"][0]=="LOSS"
        assert outcomes[f"{j}-repeat"]["0-1"][0]=="GAIN"
        assert all(row[0]!="GAIN" for row in outcomes[f"{j}-uniform"].values())
