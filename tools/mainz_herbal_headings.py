"""Render Latin/German heading and prose incipits from Basel's 1484 Mainz facsimile."""
from hashlib import sha256
import json

from tools.f49_tally import ROOT

BASE = ROOT / "literature/raw/MARGIN_COLUMN"
SAMPLES = (1, 2, 75, 150)
DIGEST = "c3e75f645db166fb41e81b60d1a42daab36d3075e5830aa6b12cbdf16fec0b6d"


def page_inventory():
    data = json.loads((BASE/"mainz1484_manifest.json").read_bytes())
    canvases, = data["sequences"]
    pages = canvases["canvases"]
    ranges = data["structures"]
    covered = [page for r in ranges if ": " in r.get("label","") or r.get("label","").startswith("L:")
               for page in r.get("canvases",[])]
    # The Latin alphabet subdivision includes an erratum in the printed L/M ranges' catalogue labels.
    if len(pages)!=350 or covered!=[p["@id"] for p in pages[10:310]]:
        raise ValueError("Check the catalogue's 150 illustrated leaves")
    return [(n, 10+2*(n-1), pages[10+2*(n-1)]["@id"]) for n in range(1,151)]


def heading_image(page):
    import numpy as np
    image = page.render(scale=.95).to_pil().convert("RGB")
    rgb = np.asarray(image).astype(int)
    r,g,b = rgb.transpose(2,0,1)
    red = (r-g>38) & (r-b>29) & (r>95)
    h,w = red.shape
    left = red[:,int(.10*w):int(.32*w)].sum(axis=1)
    right = red[:,int(.40*w):int(.76*w)].sum(axis=1)
    # Red paragraph signs precede both headings. Center their common height for inspection.
    window = max(5, int(.019*h))
    a, b = [np.convolve(v, np.ones(window), mode="same") for v in (left,right)]
    both = np.minimum(a,b)
    lo, hi = int(.43*h), int(.76*h)
    y = lo+int(both[lo:hi].argmax())
    crop = image.crop((int(.08*w), max(0,y-int(.024*h)), int(.86*w), min(h,y+int(.051*h))))
    crop.thumbnail((555, 80))
    return crop, round(float(both[y])), round(y/h,4)


def render():
    import pypdfium2 as pdfium
    from PIL import Image, ImageDraw
    filename = BASE/"mainz1484_basel.pdf"
    if sha256(filename.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError("Wrong Basel copy")
    out = ROOT/"tmp/mainz_headings"
    out.mkdir(exist_ok=True)
    pdf = pdfium.PdfDocument(filename)
    if len(pdf)!=351:
        raise ValueError("Expected repository cover and 350 scan pages")
    ledger = []
    for n, canvas, uri in page_inventory():
        if (n-1)%16==0:
            sheet = Image.new("RGB",(1190,720),"white")
        page = pdf[canvas+1]
        crop, ink, y = heading_image(page)
        if n in (33,120):
            image = page.render(scale=.78).to_pil().convert("RGB")
            w,h = image.size
            image.crop((.08*w,.48*h,.88*w,.75*h)).save(out/f"wide_{n}.png")
        page.close()
        pos = (n-1)%16
        x, top = (pos//8)*595,(pos%8)*90
        sheet.paste(crop,(x+35,top))
        ImageDraw.Draw(sheet).text((x+3,top+20),str(n),fill="black")
        ledger.append(dict(n=n,canvas=uri,red_count=ink,relative_y=y))
        if pos==15 or n==150:
            sheet.save(out/f"headings_{(n-1)//16+1:02}.jpg",quality=91)
    (out/"crops.json").write_text(json.dumps(ledger,indent=2)+"\n",encoding="utf-8")
    pdf.close()


if __name__ == "__main__":
    render()
