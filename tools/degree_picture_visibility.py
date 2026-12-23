"""External public-domain woodcuts only. Produce a private, order-scrambled visibility check."""
from hashlib import sha256
from pathlib import Path
import json
import random

import cv2
import numpy as np
from PIL import Image, ImageDraw

SOURCE = Path("downloads/degree_pictures_20261203")
OUT = Path("tmp/degree_low_resolution")
STARTS = {"Aries": 94, "Scorpio": 150, "Sagittarius": 158, "Pisces": 182}


def geometry_template():
    # Fixed diagonal chart from the Scorpio example; no scene or text in the template.
    yy, xx = np.indices((229, 229))
    frame_lines = np.minimum.reduce((abs(xx-yy), abs(xx+yy-228), xx, yy, 228-xx, 228-yy)) < 5
    inside = (xx > 50) & (xx < 178) & (yy > 50) & (yy < 178)
    reference = cv2.imread(str(SOURCE/"munich_151_750.jpg"), cv2.IMREAD_GRAYSCALE)
    return ((reference[218:447, 208:437] < 110) & frame_lines & ~inside).astype("float32")


def scenes(page, first, template):
    image = Image.open(SOURCE / f"munich_{page}_750.jpg").convert("RGB")
    h = image.height
    ink = (np.array(image.convert("L")) < 135).astype("float32")
    maps = [(s, cv2.matchTemplate(ink, cv2.resize(template, (s,s)), cv2.TM_CCORR_NORMED))
            for s in (216,221,227,231,236)]
    for row in ((1,) if first else (0,1)):
        for column in range(2):
            x = h * ((.17 if page % 2 == 0 else .31) + column*.236)
            y = h * (.325 if row == 0 else .615)
            candidates = []
            for size, scores in maps:
                left, top = round(x-size/2-27), round(y-size/2-32)
                _, strength, _, (dx,dy) = cv2.minMaxLoc(scores[top:top+65, left:left+55])
                candidates.append((strength, left+dx+size//2, top+dy+size//2, size))
            _, cx, cy, size = max(candidates)
            half = int(size*.24)
            box = (cx-half, cy-half, cx+half, cy+half)
            yield box, image.crop(box)


def median_tiles(image):
    rgb = np.asarray(image)
    return np.uint8([[np.median(cell, axis=(0,1)) for cell in np.array_split(row, 9, axis=1)]
                     for row in np.array_split(rgb, 10, axis=0)])


def main():
    OUT.mkdir(exist_ok=True)
    cases = []
    template = geometry_template()
    for sign, start in STARTS.items():
        group = []
        for offset in range(8):
            page = start + offset
            for box, crop in scenes(page, offset == 0, template):
                tile = median_tiles(crop)
                group.append((dict(sign=sign,degree=len(group)+1,page=page,box=box,
                                   tile_sha256=sha256(tile.tobytes()).hexdigest()), tile))
        assert len(group)==30
        cases.extend(group)
    random.Random(12032026).shuffle(cases)
    board = Image.new("RGB",(12*53,10*72),"white")
    draw = ImageDraw.Draw(board)
    for i, (_,tile) in enumerate(cases):
        x, y = (i%12)*53, (i//12)*72
        board.paste(Image.fromarray(tile).resize((45,50),Image.Resampling.NEAREST),(x,y+14))
        draw.text((x,y),str(i+1),fill="black")
    board.save(OUT/"unlabelled.png")
    (OUT/"address_key.json").write_text(json.dumps([k for k,_ in cases],indent=2)+"\n")


if __name__=="__main__":
    main()
