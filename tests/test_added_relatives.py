import gzip
import itertools
from statistics import mean

import pytest

from tools import added_relatives as study


def invented(*,observed_added=10,duplicate=False,missing=False):
    lines=["\t".join(study.COLUMNS)]
    for fit,view,g,model,d in itertools.product(study.VIEWS,study.VIEWS,range(43),study.MODELS,range(19)):
        simulated_added=3+(d%3)+(g%2)
        values=[fit,view,f"G{g:02}",15+int(g<34),model,d,200,10,10+observed_added,6,6+simulated_added]
        lines.append("\t".join(map(str,values)))
    if duplicate:lines.append(lines[1])
    if missing:lines.pop()
    return gzip.compress(("\n".join(lines)+"\n").encode(),mtime=0)


def test_complete_integer_accounting_and_support():
    raw=invented()
    reduced=study.ledger(raw)
    assert reduced==study.ledger(raw,True)
    row=reduced["ZL_EVA__IT_EVA"]["POST_EVENT_IDENTITY"]["G00"]
    assert row["added_residual_numerator"]==19*10-sum(3+i%3 for i in range(19))
    assert study.assess(reduced)["POST_EVENT_IDENTITY"]["status"]=="ADDITIONAL_SHORTFALL"
    assert study.assess(study.ledger(invented(observed_added=1)))["POST_EVENT_IDENTITY"]["status"]=="INSUFFICIENT_SUPPORT"


@pytest.mark.parametrize("option",["duplicate","missing"])
def test_reject_incomplete_or_repeated_draw(option):
    with pytest.raises(AssertionError):study.ledger(invented(**{option:True}))


@pytest.mark.parametrize("level,expected",[(.012,"ADDITIONAL_SHORTFALL"),(-.015,"ADDITIONAL_OVERPREDICTION"),(.001,"ADDITIONAL_WITHIN_BAND")])
def test_decision_branches(level,expected):
    assert study.envelope({"a":{"one":level,"two":level}})["status"]==expected


def test_sharp_bound_over_assignments_and_optimistic_complete_worlds():
    worlds={"a":dict(x=.05,y=-.01,z=.03),"b":dict(x=-.01,y=.05,z=.03)}
    fits=[mean(worlds[k][g] for k,g in zip(choice,("x","y","z")))
          for choice in itertools.product(worlds,repeat=3)]
    result=study.envelope(worlds,True)
    assert result["floor"]["mean"]==pytest.approx(min(fits))
    assert result["ceiling"]["mean"]==pytest.approx(max(fits))
    assert result["status"]=="OPEN"
    assert all(mean(v.values())>.005 for v in worlds.values())
