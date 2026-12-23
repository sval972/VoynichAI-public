"""Replay the two reported raster junctions by an explicit eight-neighbor flood fill."""
from collections import deque
from pathlib import Path
import hashlib
import json

import cv2
import numpy as np
from PIL import Image


def flood(mask, seed, box=None):
    x, y = seed
    available = mask.copy()
    assert available[y, x]
    todo = deque([(x, y)])
    available[y, x] = False
    count = inside = 0
    bottom = y
    while todo:
        x, y = todo.popleft()
        count += 1
        bottom = max(y, bottom)
        if box and box[0] <= x < box[2] and box[1] <= y < box[3]:
            inside += 1
        for yy in range(max(0, y-1), min(y+2, mask.shape[0])):
            for xx in range(max(0, x-1), min(x+2, mask.shape[1])):
                if available[yy, xx]:
                    available[yy, xx] = False
                    todo.append((xx, yy))
    return count, bottom, inside


def main():
    result = json.loads(Path("results/feasibility/row_attachment/mask_check.json").read_bytes())
    source = Path("data/images/E045/f88r_original.jpg")
    assert hashlib.sha256(source.read_bytes()).hexdigest() == result["coverage"]["image_sha256"]
    image = np.asarray(Image.open(source))
    rgb = image.astype("int16")
    green = (rgb[:,:,1] > rgb[:,:,0]+4) & (rgb[:,:,1] > rgb[:,:,2]+4)
    box = (1634,1405,1815,1504)
    ys, xs = np.where(green[box[1]:box[3],box[0]:box[2]])
    total, _, inside = flood(green, (box[0]+int(xs[0]),box[1]+int(ys[0])), box)
    expected, = result["boundary_probe"]["green_component_in_site16"]
    assert (total, inside) == (expected["total"], expected["inside"]) == (19210, 2006)
    channel = cv2.GaussianBlur(image,(0,0),1.0).max(axis=2)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(33,33))
    contrast = cv2.morphologyEx(channel,cv2.MORPH_CLOSE,kernel).astype(int) - channel
    left, top, right, bottom = (round(k*2714/1400) for k in (610,634,965,930))
    local = contrast[top:bottom,left:right]
    x, y = 1458-left, 1286-top
    assert local[y,x] == 18
    steps = []
    for threshold, start in [(17,(x,y)), (18,(x+1,y)), (18,(x-1,y+1))]:
        size, last_y, _ = flood(local > threshold,start)
        steps.append((size,last_y+top))
    assert steps == [(48864,1768),(41579,1767),(2334,1333)]
    print("Reproduced the 2006/19210 painted-region overlap and the 17/18 junction split.", steps)


if __name__ == "__main__":
    main()
