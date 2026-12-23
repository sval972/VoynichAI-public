"""Minimal useful suffix union and exhaustive name-free null/contradiction fixtures."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import json

def assemble(rows):
    by=defaultdict(list)
    for r in rows:by[r[0]].append(r)
    groups={}
    for p,rs in by.items():
        eligible=[i for i,r in enumerate(rs) if len(rs)-i>r[4]]
        if eligible:groups[p]=rs[min(eligible):]
    return groups

def floor(groups,names,c):
    universe=set(names.values())
    def charge(f):
        excess=0
        for rows in groups.values():
            tail=set();bound=0
            for r in reversed(rows):
                tail.add(names[tuple(r[:3])])
                bound=max(bound,len(tail-f)-r[4])
            excess+=bound
        return excess
    return min(charge(set(f)) for f in combinations(universe,min(c,len(universe))))

def main():
    data=json.loads(Path('results/preparation/wheel_page_survival.json').read_text())
    panel={}
    for w,r in data['development'].items():
        groups=assemble(r['singleton_sites']);rows=sum(groups.values(),[])
        addresses=[tuple(x[:3]) for x in rows]
        identical=dict.fromkeys(addresses,0)
        different={k:i%9 for i,k in enumerate(addresses)}
        checks=[floor(groups,different,c) for c in (3,4)]
        assert floor(groups,identical,3)==0 and min(checks)>0
        panel[w]=dict(rows=rows,sides=len(groups),sheets=len({x[3] for x in rows}),
                      invented_nine_label_exception_floor=checks)
    Path('results/preparation/wheel_page_candidate.json').write_text(json.dumps(panel,indent=2)+'\n')
    print([(w,len(v['rows']),v['sheets'],v['invented_nine_label_exception_floor']) for w,v in panel.items()])


if __name__=='__main__':main()
