"""Select six complete historical pairs by address only; retrieve just their twelve scans."""
from datetime import datetime,timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import Request,urlopen
from PIL import Image

PAIR=Path("results/preparation/phase1/herbal_pairs")
HOME=Path("results/preparation/phase1/six_gerard")
RAW=Path("literature/raw/GERARD_SIX_PAIRS_20261205")


def keep(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    if path.exists():
        if path.read_bytes()!=data: raise ValueError(path)
    else:
        with path.open("xb") as stream:stream.write(data)


def selection():
    raw=(PAIR/"joins.json").read_bytes()
    assert sha256(raw).hexdigest()=="297fe6860e488f1097949663c19717aab9c5d28ab7f0c06940046c7b1f521ad6"
    rows=json.loads(raw)
    def key(row):
        pages=sorted(r["leaf"] for r in row["entries"])
        return sha256(f"Gerard six whole pairs v1|{pages[0]}|{pages[1]}".encode()).hexdigest()
    ordered=sorted(rows,key=key)
    assert len({key(r) for r in ordered})==32
    return dict(selection="ascending SHA256 of Gerard six whole pairs v1|lower scan|higher scan",
                joins_sha256=sha256(raw).hexdigest(),pairs=ordered[:6],reserve_count=26,
                reserve_commitment=sha256("".join(key(r) for r in ordered[6:]).encode()).hexdigest())


def acquire():
    selected=selection()
    assert json.loads((HOME/"selection.json").read_bytes())==selected
    ledger=[]
    for pair in selected["pairs"]:
        for r in pair["entries"]:
            n=r["leaf"]
            url=f"https://archive.org/download/gri_33125012606592/page/n{n}/medium.jpg"
            path=RAW/f"n{n}.jpg"
            info=RAW/f"n{n}.json"
            if info.exists():
                entry=json.loads(info.read_bytes())
                if "sha256" in entry:assert sha256(path.read_bytes()).hexdigest()==entry["sha256"]
                ledger.append(entry)
                continue
            entry=dict(leaf=n,printed=r["printed"],url=url,date=datetime.now(timezone.utc).isoformat(),
                       rights="Getty copy gri_33125012606592. Item metadata NOT_IN_COPYRIGHT. Gerard and Johnson, 1633.")
            try:
                with urlopen(Request(url,headers={"User-Agent":"VoynichAI historical research/1.0"}),timeout=27) as response:
                    data=response.read(4*1024**2+1)
                assert len(data)<=4*1024**2
                with Image.open(BytesIO(data)) as im:
                    assert im.format=="JPEG"
                    entry["size"]=im.size
                    im.verify()
                keep(path,data)
                entry.update(sha256=sha256(data).hexdigest(),bytes=len(data))
            except Exception as e:
                entry.update(fault=type(e).__name__+": "+str(e))
            keep(info,(json.dumps(entry,sort_keys=True,indent=2)+"\n").encode())
            ledger.append(entry)
            print(n,entry.get("size",entry.get("fault")),flush=True)
    keep(RAW/"receipt.json",(json.dumps(ledger,sort_keys=True,indent=2)+"\n").encode())


if __name__=="__main__":
    import sys
    if sys.argv[1:]==["select"]:
        obj=selection()
        keep(HOME/"selection.json",(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode())
        print([[r["leaf"] for r in p["entries"]] for p in obj["pairs"]])
    elif sys.argv[1:]==["acquire"]:acquire()
    else:raise SystemExit("Choose select or acquire.")
