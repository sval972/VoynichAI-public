"""Split-checked single sides only. Return material components and ink counts, never glyph pixels."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import json
import sys
import csv
import io
from zipfile import ZipFile
from collections import defaultdict

import cv2
import numpy as np

CACHE = Path("tmp/obstacle-prefix/apertures")
OUT = Path("results/feasibility/drawing_echo")
GROUPS = (107, 15, 36, 113, 116)


def sides():
    split = json.loads(Path("data/metadata/folio_split.json").read_bytes())
    canvases = json.loads(Path("data/metadata/yale_canvases.json").read_bytes())["canvases"]
    for group in GROUPS:
        row = split[f"f{group}"]
        assert row["split"] in {"train", "validation"} and group != 99
        for face in "rv":
            label = f"{group}{face}"
            assert "f" + label in row["pages"]
            canvas, = [c for c in canvases if c["label"]["none"] == [label]]
            yield label, canvas["images"][0]["id"]
    assert split["f72"]["split"] in {"train","validation"}
    for face, oid, region in [("72v1","1006205","full"),("72r1","1006203","2342,441,1816,1911")]:
        assert "f"+face in split["f72"]["pages"]
        record, = map_rows(face,"pages")
        assert record["iiif_canvas"].endswith("/"+oid)
        yield face,record["iiif_image"].replace("/full/full/","/"+region+"/full/")


def map_rows(side,table):
    with ZipFile("tmp/allen_20261130/f"+side+".zip") as z:
        return list(csv.DictReader(io.StringIO(z.read("f"+side+"/"+table+".tsv").decode()),delimiter="\t"))


def masked_overview(side):
    im=cv2.imread(str(CACHE/(side+".jpg")))
    height,width=im.shape[:2]
    offset=(2342,441) if side=="72r1" else (0,0)
    for row in map_rows(side,"words"):
        if all(row[k] for k in ("box_x0","box_y0","box_x1","box_y1")):
            x,y,u,v=(int(row[k]) for k in ("box_x0","box_y0","box_x1","box_y1"))
            x0,y0=offset
            cv2.rectangle(im,(x-x0-8,y-y0-8),(u-x0+8,v-y0+8),(172,172,172),-1)
    # One constant colour per 20x20 pixel block safeguards unboxed writing.
    return cv2.resize(im,(width//20,height//20),interpolation=cv2.INTER_AREA)


def flanks(side, center, radius):
    """Test a physical footprint and four shifts. Use no transcription fields."""
    offset=(2342,441) if side=="72r1" else (0,0)
    im=cv2.imread(str(CACHE/(side+".jpg")),cv2.IMREAD_GRAYSCALE)
    lines=defaultdict(list)
    for row in map_rows(side,"words"):
        if row["box_x0"]:
            box=tuple(int(row[k])-offset[j%2] for j,k in enumerate(
                ("box_x0","box_y0","box_x1","box_y1")))
            lines[row["locus"]].append(box)
    records=[]
    for dx,dy in ((0,0),(-3*radius,0),(3*radius,0),(0,-3*radius),(0,3*radius)):
        x,y=center[0]+dx,center[1]+dy
        qualifying=[]
        for locus,boxes in lines.items():
            for a,b in zip(boxes,boxes[1:]):
                # Both flanks must cover the same band of rows at the aperture.
                top=max(0,y-radius,a[1],b[1])
                bottom=min(im.shape[0],y+radius+1,a[3],b[3])
                if bottom-top<5 or not (x-radius-155<=a[2]<=x-radius and
                                       x+radius<=b[0]<=x+radius+155):
                    continue
                left=im[top:bottom,max(a[0],a[2]-75,0):min(a[2],im.shape[1])]
                right=im[top:bottom,max(b[0],0):min(b[0]+75,b[2],im.shape[1])]
                if not left.size or not right.size:
                    continue
                both=((left<137).sum(axis=1)>=2)&((right<137).sum(axis=1)>=2)
                if both.sum()>=5:
                    qualifying.append(dict(line=locus,overlapping_rows=bottom-top,
                        ink_on_both_sides_rows=int(both.sum()),left_gap=x-radius-a[2],
                        right_gap=b[0]-x-radius))
        records.append(dict(offset=[dx,dy],flanks=qualifying))
    return dict(side=side,center=center,radius=radius,placements=records)


def acquire(side):
    label, url = side
    CACHE.mkdir(exist_ok=True, parents=True)
    path = CACHE / (label + ".jpg")
    if not path.exists():
        body = urlopen(url, timeout=40).read()
        assert body.startswith(b"\xff\xd8") and body.endswith(b"\xff\xd9")
        path.write_bytes(body)
    raw = path.read_bytes()
    record, = map_rows(label, "pages")
    if label != "72r1" and sha256(raw).hexdigest() != record["sha256"]:
        raise ValueError(f"Photo and map source differ at {label}")
    return dict(side=label, url=url, bytes=len(raw), sha256=sha256(raw).hexdigest())


def masks(label):
    im = cv2.imread(str(CACHE / (label + ".jpg")))
    b,g,r = cv2.split(im)
    paper = ((r.astype(int)-b>18) & (r>120)).astype("uint8")
    ys,xs = np.where(paper)
    bounds = [int(np.quantile(xs,.003)), int(np.quantile(ys,.003)),
              int(np.quantile(xs,.997)), int(np.quantile(ys,.997))]
    return im, bounds


def components(label):
    im, (l,t,r,b) = masks(label)
    # Near-neutral, dark backing or light backing. Keep compact components;
    # texture alone does not authenticate a hole.
    hi,lo=im.max(axis=2),im.min(axis=2)
    sets = {"dark": (hi<85), "light": (lo>207)&(hi-lo<23)}
    out=[]
    for kind,mask in sets.items():
        n,_,stats,centers=cv2.connectedComponentsWithStats(mask.astype("uint8"))
        for (x,y,w,h,a),(cx,cy) in zip(stats[1:],centers[1:]):
            if a<25 or max(w,h)>450 or min(w,h)<4 or a/(w*h)<.42 or not .32<w/h<3.1:
                continue
            nx,ny=(cx-l)/(r-l),(cy-t)/(b-t)
            if -.02<nx<1.02 and -.02<ny<1.02:
                out.append([kind,round(nx,4),round(ny,4),int(w),int(h),int(a),round(cx),round(cy)])
    return dict(bounds=[l,t,r,b],components=out)


if __name__ == "__main__":
    if sys.argv[1]=="acquire":
        with ThreadPoolExecutor(max_workers=3) as pool:
            rows=list(pool.map(acquire,sides()))
        (OUT/"aperture_sources.json").write_text(json.dumps(rows,indent=2)+"\n")
    elif sys.argv[1]=="overview":
        for side,_ in sides():
            cv2.imwrite(str(CACHE/(side+"-layout.png")),masked_overview(side))
    elif sys.argv[1]=="shifts":
        # Candidate centres from the masks/material geometry; 107v has
        # several plausible centres and is reported as a sensitivity only.
        cases=[("107r",(2119,2088),42),("107r",(2124,2084),36),
               ("107v",(610,2040),42),("107v",(627,1962),32),
               ("107v",(660,2050),42),("15r",(1302,1816),68),
               ("15v",(1478,1870),57),("72r1",(439,915),66)]
        result=[flanks(*case) for case in cases]
        (OUT/"aperture_shifts.json").write_text(json.dumps(result,indent=2)+"\n")
    elif sys.argv[1]=="components":
        rows={label:components(label) for label,_ in sides()}
        (CACHE/"components.json").write_text(json.dumps(rows))
