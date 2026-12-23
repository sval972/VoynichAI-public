"""Release counts only from the three reserved source slices, stopping at the E2405 boundary."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tools.phase1_latin_capacity import normalized_words
from tools.phase1_latin_pages import allocation

OUT=Path("results/preparation/phase1/whole_work")
WORKS={"Virgil":"pg227.txt","Dante":"divina_commedia.txt","Manzoni":"pg45334.txt"}
BASE=Path("results/preparation/phase1/full_cost/planning.json")


def source(name, bounds):
    filename=WORKS[name]
    path=Path("data/raw/campaign_known_inputs")/filename
    manifest=Path("results/E2359/admission")
    receipts=sum((json.loads((manifest/f).read_bytes()) for f in ("known_inputs.json","independent_works.json")),[])
    entry,=[r for r in receipts if r["file"]==filename]
    with path.open("rb") as f:
        import hashlib
        assert hashlib.file_digest(f,"sha256").hexdigest()==entry["sha256"]
    pg=name!="Dante"
    first,last={"Virgil":(47,10409),"Dante":(1,None),"Manzoni":(2182,25364)}[name]
    heading=(r"\s*(?:AENEIDOS|(?:LIBER|CAPITOLO)\s+[MDCLXVI]+\.?)\s*" if pg else
             r"(?:Canto\s+)?[IVXLCDM]+|\d+|Inferno|Purgatorio|Paradiso")
    start,stop=bounds
    pos=0
    words=[]
    blocks=[]
    in_caption=False
    with path.open(encoding="utf-8-sig") as f:
        for ln,line in enumerate(f,1):
            if ln<first:continue
            if last and ln>last:break
            line=line.strip()
            if pg:
                if in_caption:
                    if "]" not in line:continue
                    line=line.split("]",1)[1]
                    in_caption=False
                line=re.sub(r"\[Illustrazione:[^\]]*\]"," ",line,flags=re.I)
                fragment=re.search(r"\[Illustrazione:",line,re.I)
                if fragment:
                    line=line[:fragment.start()]
                    in_caption=True
            if not line:continue
            if re.fullmatch(heading,line,re.I):
                if words:
                    blocks.append((pos-len(words),pos,words))
                    words=[]
                continue
            batch=normalized_words(line.replace("æ","ae").replace("Æ","AE"))
            low=max(start-pos,0)
            high=min(len(batch),stop-pos)
            if high>low:words.extend(batch[low:high])
            pos+=len(batch)
            if pos>=stop:
                if words:blocks.append((stop-len(words),stop,words))
                break
    assert blocks[0][0]==start and blocks[-1][1]==stop
    assert all(a[1]==b[0] for a,b in zip(blocks,blocks[1:]))
    assert sum(len(b[2]) for b in blocks)==stop-start
    return blocks


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    plan=json.loads(BASE.read_bytes())["work_regions_zero_based_half_open"]
    result={}
    for name,filename in WORKS.items():
        bounds=plan[filename]
        spans=source(name,bounds)
        record=allocation(name,spans,omissions=True)
        record.update(reserved_half_open=bounds,body_runs=[[s,e] for s,e,_ in spans])
        for row in record["windows"]:
            begin=spans[row["run"]][0]
            row["source_half_open"]=[begin+row["start"],begin+row["stop"]]
        result[name]=record
    v=allocation("Vitruvius",omissions=True)
    previous=json.loads(Path("results/preparation/phase1/latin_capacity/page_windows.json").read_bytes())["Vitruvius"]
    assert {k:r for k,r in v.items() if k!="omissions"}==previous
    result["Vitruvius"]=v
    raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    p=OUT/"geometry.json"
    if p.exists():assert p.read_bytes()==raw
    else:p.write_bytes(raw)
    for n,s in result.items():
        print(n,s["pages"],s["distinct_reserved"],
              {w:min(q[w]["lines"] for q in s["support"].values()) for w in ("IT","ZL")})
    print(sha256(raw).hexdigest())


if __name__=="__main__":main()
