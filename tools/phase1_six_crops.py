"""Keep separate custody evidence for each exposed Getty page and its anonymous art crop."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from secrets import token_hex
from PIL import Image,ImageDraw
from tools.phase1_herbal_cards import strip
from tools.phase1_six_plants import RAW,HOME,keep

# Pixel rectangles on the recorded full-page inspection previews, before any trait grade.
# Each entry is (preview width,height, left,top,right,bottom).
BOX={
    1379:(390,534,120,85,234,290),1532:(359,550,4,104,163,311),
    705:(390,543,121,168,232,367),1067:(390,539,126,81,244,280),
    1048:(387,550,6,82,119,280),1275:(390,530,123,109,232,306),
    970:(390,550,2,181,270,381),796:(390,545,2,158,135,390),
    1268:(377,550,3,305,125,512),677:(390,543,117,176,231,369),
    1577:(390,520,121,282,234,472),1552:(358,550,12,117,137,316),
}


def build():
    records=json.loads((RAW/"receipt.json").read_bytes())
    assert {r["leaf"] for r in records}==set(BOX)
    path=HOME/"crop_bridge.json"
    if not path.exists():keep(path,json.dumps({str(k):token_hex(12)+".png" for k in BOX},sort_keys=True).encode())
    bridge=json.loads(path.read_bytes())
    rows=[]
    for r in records:
        n=r["leaf"];source=(RAW/f"n{n}.jpg").read_bytes()
        assert sha256(source).hexdigest()==r["sha256"]
        with Image.open(BytesIO(source)) as im:
            w,h=im.size
            pw,ph,*box=BOX[n]
            converted=[round(v*(w/pw if i%2==0 else h/ph)) for i,v in enumerate(box)]
            crop=im.crop(converted)
            image=strip(crop)
            # Synthetic exterior marks never alter the card.
            copied=im.copy()
            ImageDraw.Draw(copied).text((0,0),"EXTERIOR CANARY",fill="black")
            assert strip(copied.crop(converted))==image
        h_image=sha256(image).hexdigest()
        keep(HOME/"cards"/bridge[str(n)],image)
        rows.append(dict(scan=n,printed=r["printed"],source=r["sha256"],original_size=[w,h],
                         crop_box=converted,sha256=h_image))
    keep(HOME/"crop_custody.json",(json.dumps(rows,sort_keys=True,indent=2)+"\n").encode())
    for k in range(2):
        sheet=Image.new("RGB",(915,655),"#ddd")
        for j,r in enumerate(rows[k*6:k*6+6]):
            img=Image.open(HOME/"cards"/bridge[str(r["scan"])]);img.thumbnail((300,300))
            x=j%3*305;y=j//3*325
            sheet.paste(img,(x,y));ImageDraw.Draw(sheet).text((x+5,y+301),str(r["scan"]),fill="black")
        sheet.save(Path("tmp")/f"six_crop_custody_{k}.jpg")


if __name__=="__main__":build()
