"""Construct one paired admission/grade layout from already released widths."""
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path

from tools.separated_line_capacity import line_plan, order

SOURCE=Path("results/preparation/phase1/actual_line_geometry")
OUT=SOURCE/"shared_grade_layout.json"


def records():
    import hashlib
    roster=(SOURCE/"roster.json").read_bytes()
    receipt=json.loads((SOURCE/"new_widths.json").read_bytes())
    assert hashlib.sha256(roster).hexdigest()==receipt["roster"]
    added=receipt["missing_width_projection"]
    by={w:{} for w in ("IT","ZL")}
    groups={}
    for r in json.loads(roster)["rows"]:
        if r["stratum"]!=["1","A","H"]:
            continue
        w,l,s,g=(r[f] for f in ("witness","locator","sheet","group"))
        width=(r["measured"] or added[w+"/"+l])[0]
        assert width>=3 and groups.setdefault(g,s)==s
        by[w][l]=(s,g,width)
    return by


def allocate(by,budgets,rank):
    fit_n, test_n=budgets
    shared=sorted(by["IT"].keys() & by["ZL"].keys(),key=rank)
    matched=[]
    for l in shared:
        s,g,a=by["IT"][l]
        t,h,b=by["ZL"][l]
        assert (s,g)==(t,h)
        matched.append((l,s,a,b))
    sheets=sorted({s for _,s,_,_ in matched})
    all_sheets={s for cohort in by.values() for s,_,_ in cohort.values()}
    candidates=[]
    for n in range(1,len(sheets)):
        for subset in combinations(sheets,n):
            pool=frozenset(subset)
            rows=[r for r in matched if r[1] in pool]
            if min(sum(r[i] for r in rows) for i in (2,3))<test_n:
                continue
            plan=line_plan(rows,test_n)
            if plan:
                used=frozenset(r[1] for r in plan)
                if used==pool:
                    candidates.append((pool,plan))
    @lru_cache(maxsize=None)
    def fits(available):
        answer={}
        for w,cohort in by.items():
            rows=[(l,cohort[l][0],cohort[l][2],cohort[l][2]) for l in sorted(cohort,key=rank)
                  if cohort[l][0] in available]
            if sum(r[2] for r in rows)<fit_n:
                return None
            p=line_plan(rows,fit_n)
            if not p:
                return None
            answer[w]=[(l,s,a) for l,s,a,_ in p]
        return answer
    for (a,ap),(b,bp) in combinations(candidates,2):
        if a.isdisjoint(b):
            f=fits(frozenset(all_sheets-a-b))
            if f:
                return dict(fitting=f,admission=ap,grade=bp,grade_sheets=sorted(b))
    return None


def verify(by,plan,fit_n,test_n,rank):
    sheetwork={};groupwork={}
    for w in by:
        for role in ("fitting","admission","grade"):
            if role=="fitting":
                lines=plan[role][w]
            else:
                lines=[(l,s,a if w=="IT" else b) for l,s,a,b in plan[role]]
            locs=[l for l,_,_ in lines]
            assert len(set(locs))==len(locs) and sorted(locs,key=rank)==locs
            assert sum(n for _,_,n in lines)==(fit_n if role=="fitting" else test_n)
            for i,(l,s,n) in enumerate(lines):
                sht,grp,full=by[w][l]
                assert s==sht and 3<=n<=full and (i==len(lines)-1 or n==full)
                assert sheetwork.setdefault(s,role)==role and groupwork.setdefault(grp,role)==role
    assert sorted(s for s,role in sheetwork.items() if role=="grade")==plan["grade_sheets"]


def fixtures():
    # Independent enumeration including different lengths and unshared rows.
    for av in product((3,4),repeat=3):
        for bv in product((3,4),repeat=3):
            for extra in (False,True):
                by={w:{i:(str(i),str(i),n) for i,n in enumerate(v)} for w,v in zip(("IT","ZL"),(av,bv))}
                if extra:
                    del by["IT"][2]
                    by["IT"][3]=("3","3",4)
                p=allocate(by,(4,3),int)
                shared=by["IT"].keys() & by["ZL"].keys()
                feasible=any(all(any(l not in (a,b) and x[2]>=4 for l,x in co.items()) for co in by.values())
                             for a,b in combinations(shared,2))
                assert bool(p)==feasible
                if p:verify(by,p,4,3,int)


def main():
    fixtures()
    by=records()
    plan=allocate(by,(480,144),order)
    if plan:verify(by,plan,480,144,order)
    record=dict(plan=plan,sites={w:len(co) for w,co in by.items()},
                common=len(by["IT"].keys() & by["ZL"].keys()))
    with OUT.open("x") as f:json.dump(record,f,indent=1)
    print(record["sites"],record["common"],plan and plan["grade_sheets"])


if __name__=="__main__":main()
