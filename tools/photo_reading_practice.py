"""One-shot, producer-local reading exercise. No corpus input or target seed."""
from hashlib import sha256
import json
from pathlib import Path
from random import SystemRandom
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "cache/photo-reading-practice"
FONT = ROOT / "literature/raw/F1R_MSI/EVA2.ttf"


def build():
    if OUT.exists():
        raise FileExistsError("Keep original practice, including failed responses")
    OUT.mkdir()
    font = ImageFont.truetype(str(FONT), 60)
    rows = [("clear",w) for w in SystemRandom().sample(["daiin","dain","daiiin"],2)]
    rows += [("clear",SystemRandom().choice(["chody","chady"])),("gap",None),("lost",None)]
    SystemRandom().shuffle(rows)
    image = Image.new("RGB",(650,150*len(rows)),"white")
    draw = ImageDraw.Draw(image)
    key = {}
    for i,(kind,w) in enumerate(rows):
        y = 150*i
        draw.text((15,y+14),str(i+1),fill="black")
        draw.text((65,y),"or",font=font,fill="black")
        draw.text((470,y),"ar",font=font,fill="black")
        if kind == "clear":
            draw.text((212,y),w,font=font,fill="black")
            x = 212 + round(font.getlength(w)/2)
        elif kind == "gap":
            draw.text((176,y),"dar",font=font,fill="black")
            end = 176 + round(font.getlength("dar"))
            draw.text((end+20,y),"dy",font=font,fill="black")
            x = end+10
        else:
            draw.rectangle((200,y+10,390,y+86),fill="#888888")
            x = 270
        draw.polygon([(x,y+89),(x-6,y+102),(x+6,y+102)],fill="#234296")
        key[str(i+1)] = dict(status=kind,reading=w)
    image.save(OUT/"items.png")
    (OUT/"producer-key.json").write_text(json.dumps(key,sort_keys=True),"utf8")
    chart = Image.new("RGB",(600,180),"white")
    d = ImageDraw.Draw(chart)
    for i,c in enumerate(["a","o","d","i","n","y","ch","r"]):
        x,y = 145*(i%4),90*(i//4)
        d.text((x+5,y+12),c,fill="black")
        d.text((x+32,y-5),c,font=font,fill="black")
    chart.save(OUT/"convention.png")
    return {p.name:sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()}


if __name__ == "__main__":
    print(build())
