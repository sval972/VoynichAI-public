"""Check a nontrivial three-way Hall obstruction and a missing proof branch."""
from copy import deepcopy
from tools.length_slots_certificate import solve
from tools.length_slots_audit import verify


if __name__=="__main__":
    p=[[[1,2]]*2,[[2,3]]*2,[[1,3]]*2]
    row=solve(p,cap=2)
    assert row["proof"] and row["proof"][2]
    assert verify(p,row,cap=2)["interval"]==[3,4]
    damaged=deepcopy(row);damaged["proof"][2].pop()
    try:verify(p,damaged,cap=2)
    except (AssertionError,ValueError):pass
    else:raise AssertionError("missing branch passed")
    print("Three-way exclusion checked; omitted proof child rejected.")
