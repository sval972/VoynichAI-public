"""Prepare three already exposed historical images and three invented practice cards."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import secrets
import struct
from PIL import Image, ImageDraw

SOURCE=Path("literature/raw/MARGIN_COLUMN")
BASE=Path("results/preparation/phase1/c2")
# Pixel rectangles from independently addressed full pages, checked with expanded margins.
CROPS={85:(459,1326,1050,2325),1049:(712,1103,1367,1961),1601:(653,382,1260,1495)}


def digest(data):
    return sha256(data).hexdigest()


def strip(image):
    # Wash out pale reverse-side type before resampling. Weak features may disappear.
    ink=image.convert("L").point(lambda v: 255 if v>157 else min(200,v))
    ink.thumbnail((440,440),Image.Resampling.LANCZOS)
    card=Image.new("L",(480,480),255)
    card.paste(ink,((480-ink.width)//2,(480-ink.height)//2))
    stream=BytesIO()
    card.save(stream,format="PNG")
    out=stream.getvalue()
    p=8
    while p<len(out):
        length=struct.unpack(">I",out[p:p+4])[0]
        assert out[p+4:p+8] in (b"IHDR",b"IDAT",b"IEND")
        p+=12+length
    assert p==len(out)
    return out


def invented(which,marker):
    im=Image.new("RGB",(480,540),"white")
    d=ImageDraw.Draw(im)
    d.text((8,6),marker,fill="black")
    if which<2:
        d.line((210,368,210,134), fill="black",width=5)
        for x,y,x2,y2 in [(110,180,210,236),(210,205,304,170),(123,253,210,302)]:
            d.ellipse((min(x,x2),min(y,y2),max(x,x2),max(y,y2)),outline="black",width=3)
        if which==0:
            for x,y in [(210,115),(193,127),(227,127),(199,144),(222,144)]:
                d.ellipse((x-10,y-10,x+10,y+10),outline="black",width=3)
            d.ellipse((204,124,216,136),fill="black")
            for x,y in [(156,417),(190,425),(213,412),(242,420),(270,399)]:
                d.line((210,368,x,y),fill="black",width=3)
        else:
            d.rectangle((83,100,341,212),fill=190)
            d.rectangle((83,327,341,430),fill=190)
            for y in (103,330):
                for xx in range(92,320,13):
                    d.line((xx,y,xx+20,y+70),fill=100,width=2)
    else:
        d.rectangle((115,180,320,350),outline="black",width=5)
        d.line((112,180,214,90,323,180),fill="black",width=5)
        d.rectangle((196,274,238,347),outline="black",width=4)
    im.info["Comment"]=marker
    return strip(im.crop((20,65,450,448)))


def build():
    rights=json.loads((SOURCE/"sources.json").read_bytes())
    BASE.mkdir(parents=True,exist_ok=True)
    private=BASE/"custody.json"
    cards={}
    for leaf,box in CROPS.items():
        name=f"gerard_getty_leaf{leaf}.jpg"
        raw=(SOURCE/name).read_bytes()
        assert digest(raw)==rights[name]["sha256"] and "NOT_IN_COPYRIGHT" in rights[name]["rights_version"]
        im=Image.open(BytesIO(raw))
        cards["h"+str(leaf)]=strip(im.crop(box))
    for idx in range(3):
        a=invented(idx,"CUSTODY ALPHA")
        assert a==invented(idx,"HIDDEN BETA")
        cards["s"+str(idx)]=a
    assert len(set(cards.values()))==6
    if private.exists():
        key=json.loads(private.read_bytes())
    else:
        key={k:secrets.token_hex(9) for k in cards}
        private.write_bytes((json.dumps(key,sort_keys=True)+"\n").encode())
    dest=BASE/"reader"
    dest.mkdir(exist_ok=True)
    for k,b in cards.items():
        path=dest/(key[k]+".png")
        if path.exists():
            assert path.read_bytes()==b
        else:
            path.write_bytes(b)
    assert set(p.name for p in dest.iterdir())=={v+".png" for v in key.values()}
    return {p.name:digest(p.read_bytes()) for p in sorted(dest.iterdir())}


if __name__=="__main__":
    print(json.dumps(build(),sort_keys=True))
