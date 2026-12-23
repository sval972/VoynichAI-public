"""Check the exact comparator on a toy alphabet; test both orientations from a linked peer."""
from itertools import permutations,product,combinations
from collections import Counter,defaultdict
from unittest.mock import patch
from pathlib import Path
import json
from tools import verse_address_disk as main

def verify():
    # Enumerate all true independent substitution tables for three states.
    abc=(0,1,2)
    for groups in ( [[(0,0),(1,1)],[(0,1),(2,0)]],
                    [[(0,0),(1,1)],[(0,1),(1,1)]],
                    [[(0,1),(1,0)],[(1,0),(2,1)],[(0,0),(2,0)]] ):
        for query in abc:
            for candidate in abc:
                linked=groups+[[(0,query),(1,candidate)]]
                brute=any(all(len({tables[s].index(c) for s,c in g})==1 for g in linked)
                          for tables in product(permutations(abc),repeat=3))
                assert main.feasible(main.assemble(linked),3)==brute
    alphabet=(0,1,2,3)
    links=[[(s,(x+s)%4) for s in range(3) if s!=1 or x!=2] for x in alphabet]
    # A second held-out B cell gives the independent comparator two options.
    links[3]=[edge for edge in links[3] if edge[0]!=1]
    ok,guess=main.forecast(links,{"query":2},alphabet)
    assert ok and guess["query"]==["distinctive",3]

def audit():
    saved=main.OUT
    previous=main.forecast
    def both(links,offers,alphabet):
        ok,first=previous(links,offers,alphabet)
        if not ok:return ok,first
        # Only use the reverse orientation when fit directly showed C for this A.
        ac={x:y for group in links for s,x in group for t,y in group if (s,t)==(0,2)}
        other=[[(2-s,c) for s,c in group] for group in links]
        _,second=previous(other,{h:ac.get(a) for h,a in offers.items()},alphabet)
        for h,(stat,y) in second.items():
            if stat in ("contradiction","distinctive","independent_forced"):
                old,x=first[h]
                if stat=="contradiction" or old=="contradiction" or (x is not None and y!=x):
                    first[h]=["contradiction",None]
                elif x is None:first[h]=[stat,y]
        return ok,first
    with patch.object(main,"forecast",both),patch.object(main,"OUT",saved/"orientation_audit"):
        main.main()
    for name,folder in (("primary",saved),("audit",saved/"orientation_audit")):
        data=json.loads((folder/"graded.json").read_bytes())
        summary={}
        for view,mode in product(("written","expanded"),main.MODES):
            records={p:v for p,v in data["panels"].items() if p.startswith(f"{view}/{mode}/")}
            total=sum((Counter(v["counts"]) for v in records.values()),Counter())
            summary[view+"/"+mode]=dict(totals=total,
                productive_triples=len({p.split("/")[2] for p,v in records.items() if v["counts"].get("pair_distinctive_correct")}),
                productive_verses=sum(bool(v["counts"].get("pair_distinctive_correct")) for v in records.values()),
                fit_consistent_triples=sum(v["fit_consistent"] for p,v in records.items() if p.endswith("/2")),
                fit_assertions=sum((Counter(v["fit"]) for p,v in records.items() if p.endswith("/2")),Counter()))
        (folder/"summary.json").write_text(json.dumps(summary,indent=1))
        print(name,[(key,summary[key]["totals"].get("pair_distinctive_correct",0))
                    for key in summary if key.endswith(("ordinal","/oracle"))])
if __name__=="__main__":
    verify()
    audit()
