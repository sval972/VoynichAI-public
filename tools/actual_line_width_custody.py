"""Count widths inside the authorized frozen line selection. No token leaves SQLite."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import json
from src.corpus.atomic_units import UnitMap
from tools import separated_line_capacity as s
from tools.actual_line_roster import OUT,sha,put

PIN="b3e473d9c2c5cc535112541f80259942459f553171152866e4024379c2c7026d"


def widths():
    path=OUT/"roster.json"
    assert sha(path)==PIN
    rows=json.loads(path.read_bytes())["rows"]
    sources=json.loads(Path("data/metadata/E008_documentary_sources.json").read_bytes())["files"]
    maps={}
    for wit,name in (("IT","STA-EvaT_def.bit"),("ZL","STA-Eva_def.bit")):
        rec,=[r for r in sources if r["name"]==name]
        assert sha(Path(rec["path"]))==rec["sha256"]
        maps[wit]=UnitMap.read(rec["path"])
    def count(wit,word):
        try:return len(maps[wit].encode(word)[0])
        except ValueError:return None
    result={};checks=Counter()
    with s.prior.connection() as db:
        db.execute("PRAGMA query_only=ON")
        db.create_function("sta_width",2,count,deterministic=True)
        for r in rows:
            w,l=r["witness"],r["locator"]
            query="""WITH picked AS MATERIALIZED (
             SELECT source_id,record_json FROM loci WHERE source_id=? AND locus_id=?
             AND page=? AND folio_group=? AND split=? AND locus_type IN ('P0','P1')
             AND alphabet=? AND json_array_length(record_json,'$.strict_tokens')=?),
             lengths AS MATERIALIZED (
             SELECT length(t.value) a,sta_width(p.source_id,t.value) b FROM picked p,
             json_each(p.record_json,'$.strict_tokens') t)
             SELECT (SELECT count(*) FROM picked), count(*),count(b),sum(a),sum(b) FROM lengths"""
            row,=db.execute(query,(w,l,r["page"],r["group"],r["split"],maps[w].alphabet,r["words"]))
            n,nt,ok,a,b=row
            pair=[a,b] if (n,nt,ok)==(1,r["words"],r["words"]) and nt else None
            if r["measured"]:
                assert pair==r["measured"]
                checks[w]+=1
            else:result[w+"/"+l]=pair
    assert dict(checks)=={"IT":88,"ZL":23} and len(result)==98
    put(OUT/"new_widths.json",dict(roster=PIN,checked=checks,missing_width_projection=result))
    return rows,result


def solve(rows,measured):
    out={}
    by={(r["witness"],r["locator"]):r for r in rows}
    for name,ws in (("IT",("IT",)),("ZL",("ZL",)),("shared",("IT","ZL"))):
        for ix,unit in enumerate(("EVA","STA")):
            strata=defaultdict(lambda:defaultdict(list))
            for (w,l),r in by.items():
                if w!=ws[0] or not all((v,l) in by and by[v,l]["stratum"]==r["stratum"] for v in ws):continue
                ps=[by[v,l]["measured"] or measured[v+"/"+l] for v in ws]
                assert all(p is not None for p in ps), "unresolved width: retain the prior interval"
                if min(p[ix] for p in ps)>=3:
                    strata["/".join(r["stratum"])][r["sheet"]].append((l,r["sheet"],ps[0][ix],ps[-1][ix]))
            data={}
            for key,groups in strata.items():
                caps=[[sum(r[d] for r in rr) for rr in groups.values()] for d in (2,3)]
                ceiling=min(map(sum,caps))//768 if all(s.upper(c) for c in caps) else 0
                plan=s.witness(groups,s.BUDGET) if ceiling else None
                if plan:
                    assert all({r[1] for r in a}.isdisjoint({r[1] for r in b}) for a,b in combinations(plan,2))
                    for t,lines in zip(s.BUDGET,plan,strict=True):
                        assert sum(r[2] for r in lines)==sum(r[3] for r in lines)==t
                        for i,(l,sh,a,b) in enumerate(lines):
                            full,=[r for r in groups[sh] if r[0]==l]
                            assert min(a,b)>=3 and ((a,b)==full[2:] or i==len(lines)-1 and a<=full[2] and b<=full[3])
                data[key]=dict(lines=sum(map(len,groups.values())),sheets=len(groups),units=[sum(z) for z in caps],
                               triple_lower=int(bool(plan)),triple_upper=ceiling if plan else 0,witness=plan)
            out[name+"/"+unit]=data
    put(OUT/"capacity.json",out)


if __name__=="__main__":solve(*widths())
