"""Synthetic-only runtime measurement and known half-target insertion."""
import json
from pathlib import Path
from random import Random
from time import monotonic
from tools.cyclic_exception_cost import fixed, envelope
from tools.audit_cyclic_exception_cost import exhaustive_cost

def main():
    # Measure complete fixed-order scans on 29 abstract types and 740 fresh
    # stretches; no native masks, identities or frequencies enter the timing.
    rng=Random(239812)
    alphabet="abcdefghijklmnopqrstuvwxyzABC"
    spans=["".join(rng.choices(alphabet,k=34)) for _ in range(740)]
    from itertools import combinations
    orders=list(combinations(alphabet,3))
    picked=rng.sample(orders,64)
    start=monotonic()
    for a,b,c in picked:
        fixed(spans,(a,b,c))
        fixed(spans,(a,c,b))
    seconds=monotonic()-start
    actual=envelope(["aab"])
    assert actual["upper"]==actual["lower"]==exhaustive_cost(["aab"])["cost"]==1
    result=dict(stretches=740,units=25160,types=29,measured_orders=128,
                seconds=round(seconds,3),all_orders=29+406+2*len(orders),
                estimated_option_scan_seconds=round(seconds*(29+406+2*len(orders))/128,2),
                one_detectable_insertion=dict(original=3,required=2,cost=1,retained=2))
    print(result)
    (Path("results/preparation/20261203_cyclic_exceptions")/"timing.json").write_text(
        json.dumps(result,indent=2)+"\n")
if __name__=="__main__":main()
