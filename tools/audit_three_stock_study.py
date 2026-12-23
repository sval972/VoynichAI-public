"""Independently recover the enrolled inventory with SQL ordinal joins after release."""
from collections import Counter
from pathlib import Path
import gzip
import json
import re
from tools.check_three_stock import replay
from tools.three_stock_study import released
from tools.three_stock_frame import OUT,connection

JOIN = """
WITH local AS (
 SELECT locus_id,source_id,eligible,json_extract(record_json,'$.line_analysis_eligible') ok,
 json_extract(record_json,'$.strict_tokens') ts, json_array_length(record_json,'$.segments') n
 FROM loci WHERE folio_group=? AND page=? AND split=? AND source_id IN ('IT','ZL')
 AND locus_type IN ('P0','P1')
), matched AS (
 SELECT locus_id FROM local GROUP BY locus_id
 HAVING count(*)=2 AND count(DISTINCT source_id)=2 AND min(eligible)=1 AND min(ok)=1
 AND min(n)=max(n) AND count(ts)=2 AND min(n=json_array_length(ts))=1
)
SELECT x.value,y.value FROM matched m
 JOIN local a ON a.locus_id=m.locus_id AND a.source_id='IT'
 JOIN local b ON b.locus_id=m.locus_id AND b.source_id='ZL'
 JOIN json_each(a.ts) x JOIN json_each(b.ts) y ON x.key=y.key
"""


def audit():
    released()
    roster=json.loads((OUT/"frame.json").read_bytes())
    views={k:Counter() for k in ("agreed","IT","ZL")}
    with connection() as db:
        for _,_,group,page,split in roster["pages"]:
            for a,b in db.execute(JOIN,(group,page,split)):
                views["IT"][a]+=1
                views["ZL"][b]+=1
                if a==b:views["agreed"][a]+=1
    assert views["IT"].total()==views["ZL"].total()==roster["counts"]["paired_slots"]
    output={}
    translation={"C":"ch","S":"sh","K":"ckh","T":"cth","P":"cph","F":"cfh"}
    for p in sorted(OUT.glob("*.json.gz")):
        if ".safe." in p.name:continue
        name=p.name.split(".")[0]
        c=json.loads(gzip.decompress(p.read_bytes()))
        assert replay(c)
        if "_" in name:
            view,unit=name.split("_")
            mapped={}
            for w,n in zip(c["words"],c["counts"]):
                decoded="".join(translation.get(v,v) for v in w) if unit=="compound" else w
                if unit=="compound":
                    tokens=re.findall("cth|ckh|cph|cfh|sh|ch|.",decoded)
                    assert tokens==[translation.get(v,v) for v in w]
                assert decoded not in mapped
                mapped[decoded]=n
            assert mapped==dict(views[view])
        alt=c.get("alternative")
        if alt:
            updated=list(c["cuts"])
            j=c["words"].index(alt["word"])
            assert alt["old"]==updated[j] and alt["new"]!=updated[j]
            assert "".join(alt["new"])==c["words"][j]
            updated[j]=alt["new"]
            assert [len({r[s] for r in updated}) for s in range(3)]==alt["sizes"]
            assert max(alt["sizes"])==c["upper"]
        output[name]=dict(types=len(c["words"]),occurrences=sum(c["counts"]),lower=c["lower"],upper=c["upper"],
                          stocks=list(map(len,c["stocks"])),alternative=alt)
    assert {"agreed_raw","agreed_compound","IT_raw","IT_compound","ZL_raw","ZL_compound","planted"}<=output.keys()
    (OUT/"audit.json").write_text(json.dumps(output,indent=2)+"\n")
    print([(k,r["types"],r["lower"]["0"],r["upper"]) for k,r in output.items()])


if __name__=="__main__":audit()
