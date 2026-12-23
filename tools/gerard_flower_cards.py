"""Mask identifying text and rotate the card order before a visual flower census."""
from hashlib import sha256
from html.parser import HTMLParser
import gzip
import json
import re
import secrets

from PIL import Image, ImageDraw
from tools.gerard_flower_panel import roster
from tools.herbal_control_opportunity import BASE


class Redactions(HTMLParser):
    def __init__(self):
        super().__init__()
        self.page=None
        self.words=[]
        self.box=None

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        kind=a.get("class")
        if kind not in {"ocr_page","ocrx_word"}:
            return
        bbox=re.search(r"bbox (\d+) (\d+) (\d+) (\d+)",a["title"])
        if bbox is None:
            raise ValueError("Missing OCR coordinates")
        x=tuple(map(int,bbox.groups()))
        if kind=="ocr_page":
            self.page=x
        else:
            self.box=x

    def handle_data(self,s):
        if self.box is not None and s.strip():
            self.words.append(self.box)
            self.box=None

    def handle_endtag(self,tag):
        if tag=="span":
            self.box=None


def prepare():
    work=BASE/"E2377_cards"
    work.mkdir(exist_ok=True)
    pairs,rows=roster()
    leaves=sorted(rows[p]["leaf"] for pair in pairs for p in pair)
    metadata={v["leaf"]:v for v in rows.values()}
    if len(set(leaves))!=24:
        raise ValueError("Historical roster changed")
    key=work/"order.json"
    if not key.exists():
        ordered=leaves[:]
        secrets.SystemRandom().shuffle(ordered)
        with key.open("x") as f: json.dump(ordered,f)
    order=json.loads(key.read_bytes())
    if sorted(order)!=leaves:
        raise ValueError("Wrong saved order")
    index=json.loads(gzip.decompress((BASE/"gerard_getty_hocr_index.json.gz").read_bytes()))
    sources={}
    with (BASE/"gerard_getty_hocr.html").open("rb") as stream:
        for i,leaf in enumerate(order,1):
            path=BASE/("gerard_flower_n"+str(leaf)+".jpg")
            if not path.exists():
                sources[leaf]=None
                continue
            _,_,start,end=index[leaf]
            stream.seek(start)
            ocr=Redactions()
            ocr.feed(stream.read(end-start).decode("utf8"))
            ocr.close()
            original=Image.open(path).convert("RGB")
            w,h=original.size
            x0,y0,ow,oh=ocr.page
            if x0 or y0:raise ValueError("Unexpected OCR coordinate system")
            draw=ImageDraw.Draw(original)
            for x,y,X,Y in ocr.words:
                draw.rectangle((x*w/ow-2,y*h/oh-2,X*w/ow+2,Y*h/oh+2),fill="white")
            x,y,X,Y=metadata[leaf]["box"]
            crop=original.crop((round(x*w),round(y*h),round(X*w),round(Y*h)))
            crop.thumbnail((510,610))
            ident=f"{i:02d}"
            crop.save(work/(ident+".png"))
            sources[leaf]=dict(sha256=sha256(path.read_bytes()).hexdigest(),
                               card_sha256=sha256((work/(ident+".png")).read_bytes()).hexdigest())
        for start in range(0,24,6):
            sheet=Image.new("RGB",(3*385,2*433),"#eeeeee")
            draw=ImageDraw.Draw(sheet)
            for j in range(6):
                i=start+j+1
                code=f"{i:02d}"
                x,y=(j%3)*385,(j//3)*433
                path=work/(code+".png")
                if path.exists():
                    card=Image.open(path)
                    card.thumbnail((376,405))
                    sheet.paste(card,(x+(385-card.width)//2,y+2))
                draw.text((x+10,y+410),code,fill="black")
            sheet.save(work/(f"sheet{start//6+1}.jpg"),quality=91)
    (work/"sources.json").write_text(json.dumps(sources,indent=2),encoding="utf8")
    print("24 enrolled historically;",sum(v is not None for v in sources.values()),"available")


if __name__=="__main__":
    prepare()
