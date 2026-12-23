"""Synthetic checks and an exact independent replay of the sheet-weighted power."""
from fractions import Fraction
from math import comb
import json

from tools.drawing_echo_calibration import OUT, event, oracle
from tools.drawing_echo_support import parse


def test_frame_sees_only_structure_and_compound_lengths():
    def width_only(text):
        return parse(dict(raw_text=text,invalid_locus=False,flags=[],line_analysis_exclusions=[]))
    assert width_only("chka<->shea") == width_only("qop<->abc") == ([3,3],[1],False)
    assert event(("ch","k","a"),("ch","k","a"))=="whole"
    assert event(("ch","k","a"),("ch","k","a","p"))=="partial"
    assert event("abc","abd")=="different"
    assert event("ab","ab")=="unassessable"


def sheet_distribution(p):
    # 11 singletons worth two half-sheet units, two doubletons worth one
    # unit per hit. For exchangeable Bernoulli pairs cov = rho*p*(1-p).
    joint = p*p + Fraction(1,10)*p*(1-p)
    pairs = [1-2*p+joint, 2*(p-joint), joint]
    distribution = [Fraction(1)]
    for block in [[1-p,0,p]]*11 + [pairs]*2:
        updated = [Fraction(0)]*(len(distribution)+2)
        for a,prob in enumerate(distribution):
            for b,weight in enumerate(block):
                updated[a+b] += prob*weight
        distribution = updated
    assert sum(distribution)==1
    return distribution


def test_analytic_power_matches_saved_simulation():
    result=json.loads((OUT/"controls.json").read_bytes())
    assert sorted(result["sheets"].values())==[1]*11+[2]*2
    row=next(r for r in result["clustered_controls"] if abs(r["ordinary"]-1/15)<1e-8)
    null=sheet_distribution(Fraction(1,15))
    alt=sheet_distribution(Fraction(1,6))
    critical=next(k for k in range(len(null)) if sum(null[k+1:])<=Fraction(1,20))
    assert critical==5 and abs(row["strict_threshold"]-critical/26)<1e-10
    for sim,dist in [(row["false_admission"],null),(row["power"],alt)]:
        assert abs(sim-float(sum(dist[critical+1:])))<.007
    assert .37<oracle(15,1/15)<.38
