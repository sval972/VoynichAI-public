"""One registered native call; regenerate from a second SQL projection for audit."""
from collections import defaultdict
import json
from pathlib import Path
import sys
from tools.pairing_release import authorize, digest
from tools.stock_pairing_controls import evaluate, offers
from tools.pairing_sheet_mask import OUT, frame

RESULT=Path("results/E2390")


def binding(mask):
    from tools.three_stock_frame import connection, WHERE
    import hashlib
    h=hashlib.sha256()
    with connection() as db:
        db.create_function("sha",1,digest)
        for s,m in mask.items():
            for group,page,split in m["pages"]:
                if not m["fit"] and split!="validation":continue
                rows=db.execute("SELECT locus_id,source_id,eligible,sha(cast(record_json as blob)) FROM loci WHERE "+
                                WHERE+" ORDER BY 1,2,3,4",(page,group,split))
                for r in rows:
                    h.update(json.dumps([s,page,*r],separators=(",",":")).encode()+b"\n")
    return h.hexdigest()


def load(mask,audit):
    from tools.three_stock_frame import connection, WHERE
    from tools.three_stock_bounds import units
    books={w:defaultdict(list) for w in ("IT","ZL")}
    with connection() as db:
        for s,m in mask.items():
            lines={(p,l):[it,zl] for p,l,it,zl in m["lines"]}
            for g,p,split in m["pages"]:
                if not m["fit"] and split!="validation":continue
                if audit:
                    rows=db.execute("WITH src AS (SELECT locus_id,source_id,record_json FROM loci WHERE "+WHERE+
                                    ") SELECT locus_id,source_id,t.key,t.value FROM src JOIN json_each("
                                    "record_json,'$.strict_tokens') t ORDER BY locus_id,source_id,t.key",(p,g,split))
                else:
                    data=db.execute("SELECT locus_id,source_id,json_extract(record_json,'$.strict_tokens') FROM loci WHERE "+
                                    WHERE+" ORDER BY locus_id,source_id",(p,g,split))
                    rows=((l,w,i,t) for l,w,raw in data if raw for i,t in enumerate(json.loads(raw)))
                seen=defaultdict(int)
                for l,w,i,t in rows:
                    assert w in ("IT","ZL")
                    take=lines[p,l][int(w=="ZL")]
                    if not take:continue
                    assert isinstance(t,str) and seen[l,w]==i and i<take
                    books[w][s].append((f"{p}/{l}/{i}",units(t,True)))
                    seen[l,w]+=1
                for (side,l),ns in lines.items():
                    if side==p:
                        assert [seen[l,w] for w in ("IT","ZL")]==ns
    return books


def run(audit):
    release=authorize()
    mask=json.loads((OUT/"mask.json").read_bytes())
    assert json.loads(json.dumps(frame()))==mask
    assert binding(mask)==(RESULT/"frame.sha256").read_text().strip()
    from tools.three_stock_bounds import units
    assert units("ackhashcth",True)=="aKaST"
    marker=RESULT/"opened.json"
    if not audit and not marker.exists():
        with marker.open("x") as f: json.dump(release,f,sort_keys=True)
    assert json.loads(marker.read_bytes())==release
    books=load(mask,audit)
    results={}
    for witness,book in books.items():
        stats=evaluate(book,mask,None,2390)
        stats.pop("oracle");stats.pop("swapped_null")
        stats["support"]="adequate" if stats["offers"]>=60 and stats["sheets"]>=6 else "unassessable"
        train,ready,_,_=offers(book,mask)
        if audit:
            from tools.pairing_audit import replay
            replay(train,ready,stats["observed"])
        stats["offers_sha256"]=digest(json.dumps(ready,separators=(",",":")).encode())
        stats["novel_candidates"]=len({w for _,group in ready for w in group})
        assert stats["novel_candidates"]==4*stats["offers"]
        results[witness]=stats
    results["joint"]=all(results[w]["observed"]["pass_gate"] for w in ("IT","ZL"))
    raw=(json.dumps(results,sort_keys=True,indent=2)+"\n").encode()
    result=RESULT/"result.json"
    if audit:
        assert result.read_bytes()==raw
        (RESULT/"audit.json").write_text(json.dumps({"match":True,"result_sha256":digest(raw),
            "release":release},indent=2)+"\n")
    elif result.exists():
        assert result.read_bytes()==raw
    else:
        with result.open("xb") as f:f.write(raw)


if __name__=="__main__":run(sys.argv[1:]==["audit"])
