"""Inspect existing f73 geometry, with only coarse cell occupancy exposed.

This writes no transcript and estimates no head-to-caption or star distances.
"""
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from zipfile import ZipFile

import cv2
import numpy as np
from PIL import Image

OUT = Path("results/feasibility/f73_orientation")
SITES = {"f73r":("1006206",(624,851)), "f73v":("1006207",(755,799))}


def connected_ink(image):
    channel = image.astype("uint8").min(axis=2)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))
    contrast = cv2.subtract(cv2.morphologyEx(channel,cv2.MORPH_CLOSE,kernel),channel)
    measurements = []
    for x,y in [(525,404),(681,404),(404,449)]:
        window = contrast[y-46:y+114,x-95:x+95]
        for threshold in (15,25,35):
            _, labels, stats, _ = cv2.connectedComponentsWithStats((window>threshold).astype("uint8"))
            ids = np.unique(labels[40:53,89:102])
            shapes = [stats[i,2:].tolist() for i in ids if i]
            largest = max(shapes,key=lambda z:z[2],default=None)
            measurements.append(dict(probe=[x,y],threshold=threshold,largest_width_height_area=largest))
    return measurements


def main():
    split=json.loads(Path("data/metadata/folio_split.json").read_bytes())
    assert split["f73"]["split"]=="validation" and set(SITES)<=set(split["f73"]["pages"])
    images=json.loads(Path("results/E2360/census_v1/images.json").read_bytes())
    landmarks=json.loads(Path("results/E2360/zodiac_landmarks.json").read_bytes())["panels"]
    OUT.mkdir(parents=True,exist_ok=True)
    evidence={}
    strips=[]
    for side,(canvas,(cx,cy)) in SITES.items():
        rec,=[r for r in images if r["label"]==side[1:]]
        image_file=Path("data/images/E2360")/rec["file"]
        assert rec["file"]==canvas+".jpg" and sha256(image_file.read_bytes()).hexdigest()==rec["sha256"]
        im=np.asarray(Image.open(image_file).convert("RGB"),dtype="float32")
        local=cv2.GaussianBlur(im,(0,0),14)
        foreground=(local.max(2)-im.max(2)>24).astype("float32")
        density=cv2.resize(foreground,(im.shape[1]//6,im.shape[0]//6),interpolation=cv2.INTER_AREA)
        for lo,hi in [(290,510),(142,310)]:
            angle=np.tile(np.linspace(0,2*np.pi,1360,dtype=np.float32),(135,1))
            radius=np.tile(np.linspace(hi,lo,135,dtype=np.float32)[:,None],(1,1360))
            grid=cv2.remap(density,(cx+radius*np.sin(angle))/6,(cy-1.03*radius*np.cos(angle))/6,cv2.INTER_NEAREST)
            strips.append(np.uint8(255*(1-np.minimum(1,1.6*grid))))
        prefix=('"'+side+'.').encode()
        # The geometric map contains a numeric ordinal and word-box metadata. Do not return readings.
        loci={json.loads(line)["inscription_id"] for line in Path("results/E2360/census_v1/inscriptions.jsonl").read_bytes().splitlines() if prefix in line}
        archive=Path("tmp/allen_20261130")/(side+".zip")
        with ZipFile(archive) as z:
            rows=list(csv.DictReader(StringIO(z.read(side+"/words.tsv").decode()),delimiter="\t"))
        bands=[q["name"] for p in landmarks if p["page"]==side for q in p.get("rings",[])]
        registers=[p["register"]["name"] for p in landmarks if p["page"]==side and "register" in p]
        evidence[side]=dict(image_sha256=rec["sha256"],map_sha256=sha256(archive.read_bytes()).hexdigest(),
                            atlas_locators=len(loci),boxed_label_loci=len(loci & {r["locus"] for r in rows}),
                            all_word_trust=dict(Counter(r["trust"] for r in rows)),keyed_rings=bands,
                            recorded_separate_registers=registers,coarse_view_center=[cx,cy])
        if side=="f73r":
            evidence[side]["exploratory_connectivity"] = connected_ink(im)
    arr=np.concatenate(strips)
    Image.fromarray(arr).save(OUT/"coarse_rings.png")
    evidence["coarse_pixels_sha256"]=sha256(arr.tobytes()).hexdigest()
    evidence["catalogue"]=dict(url="https://www.voynich.nu/q12/index.html",
        consulted="2026-12-02",rights="Copyright Rene Zandbergen; local reference.",
        sha256="3a9b4e587c9b9d0228bf87eea1b3a0e34f3fcfe4abafd71e712213e0af9132b6")
    (OUT/"audit.json").write_text(json.dumps(evidence,indent=2)+"\n")
    print(evidence)


if __name__=="__main__":
    main()
