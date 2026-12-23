"""Freeze source line metadata first, then return only usable-word counts for those rows."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import factorial,prod
from pathlib import Path
import sqlite3
import sys

BASE=Path("results/preparation/phase1")
DEST=BASE/"herbal_word_support"
PINS={"herbal_geometry.json":"fa679a9803eb8eeb23de9208a671cb54038564ff86a8c559d26ac870f959852b",
      "prose_fields.json":"86a9987b0a9e661525be7f9128f03b91e8f219d081b02d56373aa965cdcfde6d"}


def pinned(p,digest):
    raw=p.read_bytes()
    assert sha256(raw).hexdigest()==digest,p
    return json.loads(raw)


def save(name,obj):
    raw=(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode()
    p=DEST/name
    if p.exists():assert p.read_bytes()==raw
    else:p.write_bytes(raw)


def eligible():
    r=[p for p in pinned(BASE/"herbal_geometry.json",PINS["herbal_geometry.json"])["pages"]
       if p["individual_canvas"] and p["shared_metadata"]]
    assert len(r)==80
    split=json.loads(Path("data/metadata/folio_split.json").read_bytes())
    for p in r:
        g="f"+str(p["leaf"])
        assert p["leaf"]<=66 and p["split"]==split[g]["split"] and p["split"] in ("train","validation")
        assert p["page"] in split[g]["pages"]
    return r


def address_rows(db,p):
    return db.execute("""
        SELECT source_id,locus_id,locus_type,json_extract(record_json,'$.locus_number'),
               json_array_length(record_json,'$.segments')
        FROM loci WHERE page=? AND split=? AND folio_group=? AND source_id IN ('IT','ZL')
            AND json_extract(record_json,'$.invalid_locus')=0 AND locus_type IN ('P0','P1')
            AND json_extract(record_json,'$.locator') IN ('@','+','*')
            AND json_extract(record_json,'$.locus_number')!=1 AND json_extract(record_json,'$.paragraph_start')=0
            AND NOT EXISTS (SELECT 1 FROM json_each(record_json,'$.line_analysis_exclusions') WHERE value='linked_fragment')
        ORDER BY 4,3,1,2
    """,(p["page"],p["split"],"f"+str(p["leaf"]))).fetchall()


def admission(db):
    original=pinned(BASE/"prose_fields.json",PINS["prose_fields.json"])["widths"]["ordinary_no_openers"]
    result={}
    for p in eligible():
        address=defaultdict(lambda:defaultdict(list))
        rows=address_rows(db,p)
        for w,locus,role,n,width in rows:address[n,role][w].append((locus,width))
        joint=[]
        for (n,role),m in address.items():
            if len(m["IT"])!=1 or len(m["ZL"])!=1:continue
            assert m["IT"][0][0]==m["ZL"][0][0]
            joint.append([m["IT"][0][0],role,m["IT"][0][1],m["ZL"][0][1]])
        assert sum(min(r[2:]) for r in joint)==original[p["page"]]
        result[p["page"]]=dict(common=joint,unmatched={w:sum(r[0]==w for r in rows)-len(joint)
                                                       for w in ("IT","ZL")})
    return result


# Explicit project token alphabet, two certain neighbors or intact physical line end.
# Truncation and drawing-interruption flags do not preserve a reliable local boundary.
PRED="""
SELECT source_id, count(*),
    sum(s.type='text' AND length(s.value)>0 AND s.value NOT GLOB '*[^abcdefghijklmnopqrstuvxyz]*'
        AND json_array_length(record_json,'$.boundaries')=json_array_length(record_json,'$.segments')-1
        AND (s.key=0 OR (json_extract(record_json,'$.boundaries['||max(0,s.key-1)||']')='certain'
                         AND length(json_extract(record_json,'$.segments['||max(0,s.key-1)||']'))>0))
        AND (s.key=json_array_length(record_json,'$.segments')-1
             OR (json_extract(record_json,'$.boundaries['||s.key||']')='certain'
                 AND length(json_extract(record_json,'$.segments['||(s.key+1)||']'))>0))
        AND NOT EXISTS (SELECT 1 FROM json_each(record_json,'$.flags') WHERE value IN ('drawing_interruption','truncated'))),
    sum(s.key>0 AND json_extract(record_json,'$.boundaries['||max(0,s.key-1)||']')='uncertain')
FROM loci, json_each(record_json,'$.segments') s
WHERE page=? AND split=? AND folio_group=? AND locus_id=? AND locus_type=? AND source_id IN ('IT','ZL')
        AND json_extract(record_json,'$.invalid_locus')=0 AND json_extract(record_json,'$.locator') IN ('@','+','*')
        AND json_extract(record_json,'$.locus_number')!=1 AND json_extract(record_json,'$.paragraph_start')=0
        AND NOT EXISTS (SELECT 1 FROM json_each(record_json,'$.line_analysis_exclusions') WHERE value='linked_fragment')
GROUP BY 1 ORDER BY 1
"""


def resolution(pages,widths):
    groups=defaultdict(lambda:defaultdict(list))
    for p in pages:
        n=widths[p["page"]]
        if n>=44:
            groups[tuple(p["sheet"])][p["leaf"]].append((p["side"],p["split"],*p["records"][0][1:3],n//44))
    strata=Counter(tuple(sorted(tuple(sorted(v)) for v in x.values())) for x in groups.values())
    orders=prod(factorial(k) for k in strata.values())
    return dict(sides=sum(n>=44 for n in widths.values()),sheets=len(groups),exchangeable=sum(n for n in strata.values() if n>1),
                disjoint_swaps=sum(n//2 for n in strata.values()),permutations=orders,best_one_sided_tail=[1,orders])


def count(db,roster):
    old=pinned(Path("results/E2392/frame.json"),"c1c8898ba3f6521af0fb285b09ebd5c63a7841e821492a3d6c62977b7ebb9ca2")
    agreed={k for k,v in old["lines"].items() if isinstance(v.get("raw"),dict)}
    assert len(agreed)==483
    sides={}
    for p in eligible():
        t=Counter(IT=0,ZL=0,verified=0,verified_rows=0,uncertain_IT=0,uncertain_ZL=0)
        for locus,role,it,zl in roster[p["page"]]["common"]:
            result=db.execute(PRED,(p["page"],p["split"],"f"+str(p["leaf"]),locus,role)).fetchall()
            assert [r[:2] for r in result]==[("IT",it),("ZL",zl)]
            for w,n,valid,u in result:
                assert 0<=valid<=n
                t[w]+=valid
                t["uncertain_"+w]+=u
            if p["page"]+"/"+locus in agreed:
                assert it==zl==result[0][2]==result[1][2]
                t["verified"]+=it
                t["verified_rows"]+=1
        t["both"]=min(t["IT"],t["ZL"])
        sides[p["page"]]=dict(t)
    return dict(by_side=sides,summary={k:resolution(eligible(),{p:r[k] for p,r in sides.items()})
                                       for k in ("IT","ZL","both","verified")})


if __name__=="__main__":
    DEST.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(Path("data/processed/corpus.sqlite3").resolve().as_uri()+"?mode=ro",uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        roster=admission(db)
        if sys.argv[1:]==["freeze"]:
            save("roster.json",roster)
        elif sys.argv[1:]==["count"]:
            assert roster==json.loads((DEST/"roster.json").read_bytes())
            result=count(db,roster)
            save("counts.json",result)
            print(result["summary"])
        else:raise SystemExit("Use freeze or count.")
