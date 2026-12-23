"""One authorized masked physical comparison, with sealed text-side predictions."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import argparse
import gzip
import io
import json
import math
import subprocess
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results/E2334"
IMAGE="data/images/E033/originals/f111r.jpg"
REFERENCE="results/E2262/producer_output.json.gz"


def store(path,item):
    with path.open("x",encoding="utf8") as f:json.dump(item,f,ensure_ascii=True,sort_keys=True)


def imagefile(path,img):
    with path.open("xb") as f:img.save(f,format="PNG")


def projections(panel):
    assert (panel["page"],panel["locus"])==("f111r","f111r.14")
    rows=panel["rows"][panel["locus"]]
    source=rows["FG_FSG"]
    ranks=[i+2 for i,w in enumerate(source) if w in panel["pathwords"]]
    if len(ranks)!=4 or len(set(panel["pathwords"]))!=4 or any(len(r)!=len(source) for r in rows.values()):
        return {},dict(feasible=False,reason="rank multiplicity or length")
    pairs=list(combinations(ranks,2))
    def label(x,y):
        a,b=sorted((x,y),key=len)
        return "equal" if a==b else "indel" if len(b)==len(a)+1 and any(b[:i]+b[i+1:]==a for i in range(len(b))) else "other"
    predictions={f"{a}-{b}":{k:label(words[a-2],words[b-2]) for k,words in rows.items()} for a,b in pairs}
    disputed=[k for k,v in predictions.items() if v["FG_FSG"]=="indel" and all(v[x]!="indel" for x in ("ZL_EVA","IT_EVA"))]
    agreed=[k for k,v in predictions.items() if set(v.values())=={"indel"}]
    key=dict(ranks=ranks,predictions=predictions,disputed=disputed,agreed=agreed)
    return key,dict(ranks=ranks,all_pairs=pairs,feasible=len(disputed)==1 and bool(agreed))


def mask(img):
    w,h=img.size
    cut=math.ceil(w/10)
    working=img.crop((cut,0,w-cut,h))
    nav=working.crop((0,0,working.width,3*h//4))
    nw=min(1250,nav.width)
    nav=nav.resize((nw,round(nw*nav.height/nav.width)),Image.Resampling.LANCZOS)
    return working,nav


def strips(img,y0,y1):
    assert 0<=y0<y1<=3*img.height//4 and y1-y0<=350
    w=min(1250,img.width)
    assert img.width<2*w
    return [img.crop((0,y0,w,y1)),img.crop((img.width-w,y0,img.width,y1))]


def main(phase):
    if phase=="owned":
        colors=Image.new("RGB",(2622,3783),(230,0,10))
        colors.paste((0,125,10),(263,0,2359,3783))
        wk,nav=mask(colors)
        assert wk.size==(2096,3783) and nav.size==(1250,1692)
        assert nav.getextrema()==((0,0),(125,125),(10,10))
        assert all(s.size==(1250,301) for s in strips(wk,500,801))
        panel=dict(page="f111r",locus="f111r.14",pathwords=["a","ab","abc","abcd"],rows={"f111r.14":{
            "FG_FSG":["a","ab","abc","abcd"],"ZL_EVA":["a","ab","abc","zzzz"],
            "IT_EVA":["a","ab","abc","zzzz"]}})
        key,public=projections(panel)
        assert public["feasible"] and key["disputed"]==["4-5"] and public["ranks"]==[2,3,4,5]
        print("Invented masked layout, physical rank restoration and withheld-key checks passed")
        return
    OUT.mkdir(exist_ok=True)
    if phase=="key":
        store(OUT/"projection_admission.json",dict(path=REFERENCE))
        raw=(ROOT/REFERENCE).read_bytes()
        assert sha256(raw).hexdigest()=="04dea72c8458eb65751b873b53d09b35a25862e6a49c34ee63b3fcf0a533f8df"
        key,released=projections(json.loads(gzip.decompress(raw))["panel"])
        store(OUT/"sealed_key.json",key)
        released["sealed_sha256"]=sha256((OUT/"sealed_key.json").read_bytes()).hexdigest()
        store(OUT/"observer_card.json",released)
        print(released)
    elif phase=="decode":
        assert json.loads((OUT/"observer_card.json").read_bytes())["feasible"]
        store(OUT/"scan_admission.json",dict(path=IMAGE,freeze=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()))
        raw=(ROOT/IMAGE).read_bytes()
        assert len(raw)==2325154 and sha256(raw).hexdigest()=="12ea5325dcdc68d0ea9480bb369d1d95b4dc3accd1ff0d9b84beea8827cfdf31"
        with Image.open(io.BytesIO(raw)) as img:
            assert img.size==(2622,3783)
            img.load()
            wk,nav=mask(img)
        imagefile(OUT/"masked_working.png",wk)
        imagefile(OUT/"navigation.png",nav)
        print("One admitted local decode; masked navigation ready",nav.size)
    else:
        selection=json.loads((OUT/"navigation_lock.json").read_bytes())
        assert selection["located"]
        store(OUT/"strips_admission.json",selection)
        with Image.open(OUT/"masked_working.png") as img:
            for i,strip in enumerate(strips(img,*selection["y"])):
                imagefile(OUT/f"strip{i+1}.png",strip)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("owned","key","decode","strips"))
    main(parser.parse_args().phase)
