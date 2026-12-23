"""Independently verify all displayed numerical constructions and paired zero by totals."""
from collections import defaultdict
from itertools import combinations
import json
from tools.actual_line_roster import OUT,put

def main():
    rows=json.loads((OUT/"roster.json").read_bytes())["rows"]
    added=json.loads((OUT/"new_widths.json").read_bytes())["missing_width_projection"]
    capacity=json.loads((OUT/"capacity.json").read_bytes())
    by={(r["witness"],r["locator"]):r for r in rows}
    widths={k:r["measured"] or added["/".join(k)] for k,r in by.items()}
    assert all(a>=b>=3 for a,b in widths.values())
    out={}
    for scope,stats in capacity.items():
        name,unit=scope.split("/");ws=("IT","ZL") if name=="shared" else (name,)
        ix=int(unit=="STA")
        computed=defaultdict(list)
        for (w,l),r in by.items():
            if w!=ws[0]:continue
            if all((v,l) in by and by[v,l]["stratum"]==r["stratum"] for v in ws):
                computed["/".join(r["stratum"])].append(l)
        assert set(computed)==set(stats)
        proofs={}
        for st,ls in computed.items():
            rr=stats[st]
            sums=[sum(widths[v,l][ix] for l in ls) for v in ws]
            assert rr["units"]==[sums[0],sums[-1]]
            sheets={by[ws[0],l]["sheet"] for l in ls}
            assert len(sheets)==rr["sheets"]
            if rr["witness"]:
                seen=set();used_sheets=set();used_groups=set()
                for role,t in zip(rr["witness"],(480,144,144),strict=True):
                    sheets_here=set();groups_here=set()
                    for i,(l,s,a,b) in enumerate(role):
                        assert l in ls and l not in seen
                        seen.add(l)
                        assert s==by[ws[0],l]["sheet"]
                        sheets_here.add(s);groups_here.add(by[ws[0],l]["group"])
                        for wit,n in ((ws[0],a),(ws[-1],b)):
                            full=widths[wit,l][ix]
                            assert 3<=n<=full and (i==len(role)-1 or n==full)
                    assert sheets_here.isdisjoint(used_sheets) and groups_here.isdisjoint(used_groups)
                    used_sheets.update(sheets_here);used_groups.update(groups_here)
                    assert sum(r[2] for r in role)==sum(r[3] for r in role)==t
                proofs[st]="construction"
            else:
                assert min(sums)<768 or len(sheets)<3
                proofs[st]="below 768" if min(sums)<768 else "fewer than three sheets"
        out[scope]=proofs
    put(OUT/"capacity_audit.json",out)
if __name__=="__main__":main()
