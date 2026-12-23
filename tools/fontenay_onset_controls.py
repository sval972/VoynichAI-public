"""Historical-only opaque onset strips. No word spellings enter the generator."""
import hashlib
import json
from pathlib import Path
from statistics import median
from xml.etree import ElementTree as ET
from PIL import Image, ImageDraw

SRC=Path("literature/sources/fontenay")
OUT=Path("results/feasibility/fontenay")
ID="{http://www.w3.org/XML/1998/namespace}id"

def make():
    strips=[]
    # These were the first two charter images in lexical order at dispatch.
    # Additional downloads must never change the original eight controls.
    for name in ("FRAD021_15_H_107_0016.tif", "FRAD021_15_H_110_0010.tif"):
        src = SRC / name
        im=Image.open(src).convert("L")
        zones=ET.parse(next(SRC.glob("*"+src.stem+"-zones.xml")))
        lines=zones.findall(".//{*}zone[@type='line']")
        pitch=median(int(b.get("uly"))-int(a.get("uly")) for a,b in zip(lines[1:-2],lines[2:-1]))
        for i in (2,4,6,8):
            words=[e for e in lines[i] if e.get("type")=="word"]
            valid=[e for e in words[1:-1] if e.get("ana")=="ori:valid-y" and
                   e.get(ID,"").startswith("zone-w_")]
            e=valid[len(valid)//2]
            token=hashlib.sha256(("fontenay-onset-A/"+e.get(ID)).encode()).digest()
            offset=40+int.from_bytes(token[:2],"big")%70
            start=int(e.get("ulx")); y=(int(e.get("uly"))+int(e.get("lry")))//2
            crop=im.crop((start-offset,y-53,start-offset+160,y+53))
            strips.append((token.hex(),crop,dict(source=src.stem,line=i+1,id=e.get(ID),
                        onset=offset,zone_x=start,pitch=pitch)))
    OUT.mkdir(exist_ok=True,parents=True)
    canvas=Image.new("L",(2*200,4*140),255)
    dr=ImageDraw.Draw(canvas)
    key={}
    for i,(_,crop,ref) in enumerate(sorted(strips,key=lambda x:x[0])):
        label=chr(65+i)
        x,y=(i%2)*200+20,(i//2)*140+12
        canvas.paste(crop,(x,y))
        dr.text((x-17,y),label,fill=0)
        for n in range(0,160,20):
            dr.line((x+n,y+106,x+n,y+110),fill=0)
            dr.text((x+n,y+111),str(n),fill=0)
        key[label]=ref
    canvas.save("tmp/fontenay_onsets.png")
    (OUT/"onset_key.json").write_text(json.dumps(key,indent=2)+"\n")

if __name__=="__main__":
    make()
