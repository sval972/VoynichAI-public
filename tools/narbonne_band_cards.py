"""Create separately rotated views of the two bands of the Narbonne calendar."""
from hashlib import sha256
import json
from pathlib import Path
import secrets

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
PHOTO = ROOT/"literature/raw/MARGIN_COLUMN/narbonne_2_f012v013r.jpg"
WORK = ROOT/"literature/raw/MARGIN_COLUMN/E2376_cards"
DIGEST = "661e9e27c81f387edeaa80645bd1c25d50edb8bb238e1e109fbbd2080ac9462f"
CENTER = (758,1357)
BANDS = {"outer":(146,185),"inner":(107,129)}
WIDTH = 3600


def prepare():
    if sha256(PHOTO.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError("Unexpected historical photograph")
    WORK.mkdir(exist_ok=True)
    key = WORK/"origins.json"
    if not key.exists():
        with key.open("x") as f:
            json.dump({role:secrets.randbelow(WIDTH) for role in BANDS},f)
    starts = json.loads(key.read_bytes())
    source = cv2.imread(str(PHOTO))
    for role,(lo,hi) in BANDS.items():
        x = np.arange(WIDTH)[None,:]
        angle = (x+starts[role])*2*np.pi/WIDTH
        radii = np.linspace(hi,lo,(hi-lo)*3+1)[:,None]
        u = CENTER[0]+radii*np.sin(angle)
        v = CENTER[1]-radii*np.cos(angle)
        pixels = cv2.remap(source,u.astype("float32"),v.astype("float32"),cv2.INTER_LINEAR)
        length = radii.shape[0]
        canvas = Image.new("RGB",(1280,3*(length+41)),"white")
        draw=ImageDraw.Draw(canvas)
        for row in range(3):
            start = row*1200-40
            columns = np.arange(start,start+1280)%WIDTH
            strip = Image.fromarray(cv2.cvtColor(pixels[:,columns],cv2.COLOR_BGR2RGB))
            top=row*(length+41)
            canvas.paste(strip,(0,top))
            for k in range(0,1280,10):
                n=(start+k)%WIDTH
                draw.line((k,top+length,k,top+length+(10 if n%50==0 else 4)),fill="black")
                if n%50==0:
                    draw.text((k+1,top+length+9),str(n),fill="black")
        canvas.save(WORK/(role+".png"))


if __name__=="__main__":
    prepare()
