"""Render fixed nonpaired BnF feature cards and the separately labelled synthetic control."""
import json
from hashlib import sha256
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

SOURCE = Path("tmp/visconti_20261130")
OUT = Path("tmp/shape_panels_1130")
# Source-space (x, y) centres, relative to the authenticated single-slip derivatives.
SITES = {
    "a": ("control_f5.jpg", 412, 145), "b": ("control_f72.jpg", 363, 156),
    "c": ("control_f5.jpg", 689, 153), "d": ("control_f72.jpg", 555, 200),
    "e": ("control_f5.jpg", 858, 151), "f": ("control_f72.jpg", 265, 154),
}
ORDERS = {"R": "dbeagfcah", "S": "gacefbhad", "K": "fbdaec"}
# g duplicates b; h is synthetic. The other repeat is a.
def image_for(site):
    if site == "h":
        img = Image.new("L", (276,108), 255)
        pen = ImageDraw.Draw(img)
        pen.ellipse((73,47,100,68), outline=15, width=5)
        pen.line([(94,69),(93,83),(86,89)], fill=15, width=5)
        pen.line((99,51,185,48), fill=15, width=5)
        for x in [132,150]:
            pen.line((x+2,29,x-1,68),fill=15,width=5)
        return img
    fn,x,y = SITES["b" if site == "g" else site]
    with Image.open(SOURCE/fn) as src:
        crop = src.convert("L").crop((x-46,y-18,x+46,y+18))
    # Fixed local contrast and binary display remove paper colour; no shape-specific editing.
    norm = ImageOps.autocontrast(crop, cutoff=1).point(lambda v: 0 if v<138 else 255)
    return norm.resize((276,108),Image.Resampling.NEAREST)


def main():
    OUT.mkdir(exist_ok=True)
    receipts = {}
    for role,order in ORDERS.items():
        panel = Image.new("L",(330,131*len(order)),245)
        pen = ImageDraw.Draw(panel)
        for i,site in enumerate(order):
            img = image_for(site)
            top = 131*i
            panel.paste(img,(44,top))
            pen.text((5,top+45),str(i+1),fill=0)
            pen.polygon([(182,top+109),(178,top+115),(186,top+115)],fill=40)
        file = OUT/(role+".png")
        panel.save(file)
        receipts[role] = sha256(file.read_bytes()).hexdigest()
    print(json.dumps(receipts,sort_keys=True))


if __name__ == "__main__":
    main()
