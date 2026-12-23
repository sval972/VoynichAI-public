"""Describe legible printed cells in Davis's f1r table using Landini's reference typeface.

This is documentary feasibility. Nothing here reads a Voynich corpus or decodes a word.
"""
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "literature/raw/F1R_MSI"
FIGURE = "977daedbb3bd76fcd0eb38fed09c88ff65045ec0049ad8f3bd4a2e98b587e69b"
FONT = "80862a77e038d8d4359a4a677d340e9d97bb79772c64feb992a5ad4aaf9347e4"
# Palaeographer's printed character without question mark and a readable left Latin letter.
ROWS = {1:"a",2:"b",3:"c",5:"e",6:"f",7:"g",8:"h",9:"i",11:"l",14:"o",15:"p",18:"s",19:"t",21:"x"}
CANDIDATES = list("abcdefghijklmnopqrstuvwxyz") + [
    "ch","sh","Ch","Sh","ckh","cth","cph","cfh","in","iin","iiin","an","ain","aiin",
    "aiiin","ir","iir","ar","al","il","iin","am","im","or","ol","ee","eee","ii","iii"
]


def fit_mask(im):
    ink = ImageOps.invert(im.convert("L"))
    box = ink.point(lambda x: 255 if x>=65 else 0).getbbox()
    if not box:
        raise ValueError("Empty reference")
    ink = ink.crop(box)
    ink.thumbnail((72,72),Image.Resampling.LANCZOS)
    scale = 72/max(ink.size)
    ink = ink.resize((round(ink.width*scale),round(ink.height*scale)),Image.Resampling.BICUBIC)
    canvas = Image.new("L",(80,80))
    canvas.paste(ink,((80-ink.width)//2,(80-ink.height)//2))
    return np.asarray(canvas,dtype=float)/255


def template(text,font):
    page = Image.new("L",(500,210),255)
    ImageDraw.Draw(page).text((10,0),text,font=font,fill=0)
    return fit_mask(page)


def inventory():
    p,f = BASE/"davis_f1r_table.png",BASE/"EVA2.ttf"
    if sha256(p.read_bytes()).hexdigest()!=FIGURE or sha256(f.read_bytes()).hexdigest()!=FONT:
        raise ValueError("Source changed")
    figure = Image.open(p).convert("L")
    image = np.asarray(figure)
    rules = np.where((image[:,390:527]<190).sum(1)>125)[0]
    lines = [int(group[0]) for group in np.split(rules,np.where(np.diff(rules)>1)[0]+1)]
    if len(lines)!=25:
        raise ValueError("Unexpected grid")
    font = ImageFont.truetype(str(f),88)
    templates = {k:template(k,font) for k in CANDIDATES}
    result = {}
    for row,latin in ROWS.items():
        cell = fit_mask(figure.crop((431,lines[row]+2,484,lines[row+1]-1)))
        # Compare soft ink overlap in the same aspect-preserving frame.
        similarities = {k:np.minimum(cell,a).sum()/np.maximum(cell,a).sum() for k,a in templates.items()}
        result[latin] = sorted(similarities.items(),key=lambda v:-v[1])[:3]
    return result


if __name__ == "__main__":
    for latin,opts in inventory().items():
        print(latin,[(k,round(v,3)) for k,v in opts])
