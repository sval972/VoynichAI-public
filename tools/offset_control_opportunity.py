"""Inspect the image availability of *known* pigment contacts, excluding every proposed new contact."""
import hashlib
import json
from argparse import ArgumentParser
from urllib.request import urlopen

import numpy as np
from PIL import Image

from tools.f49_tally import MANIFEST, ROOT

Q13 = [(77,82),(78,81),(75,84),(76,83),(79,80)]
Q20 = [(105,114),(104,115),(106,113),(107,112),(108,111),(103,116)]
PAIRS = [("f104v","f105r"),("f105v","f106r"),("f108v","f111r")]
CACHE = ROOT / "data/images/known_offset_opportunity"


def proposals():
    manifest = json.loads(MANIFEST.read_bytes())
    result = {}
    for q, order in ((13,Q13),(20,Q20)):
        edges = [(f"f{v}v",f"f{r}r") for (_,v),(r,_) in zip(order,order[1:])]
        result[q] = [pair for pair in edges if all(manifest[p[:-1]]["split"] in ("train","validation") for p in pair)]
    return result


def collect():
    allowed = {p for edge in PAIRS for p in edge}
    forbidden = {p for edges in proposals().values() for pair in edges for p in pair}
    if allowed & forbidden:
        raise ValueError("Proposed noncurrent contact overlaps known pages")
    m = json.loads(MANIFEST.read_bytes())
    cat = json.loads((ROOT/"data/metadata/yale_canvases.json").read_bytes())["canvases"]
    CACHE.mkdir(exist_ok=True,parents=True)
    log = []
    for p in sorted(allowed):
        group = p[:-1]
        if m[group]["split"] not in ("train","validation") or p not in m[group]["pages"]:
            raise ValueError("Protected folio")
        c, = [c for c in cat if c["label"]["none"]==[p[1:]]]
        w,h=c["width"],c["height"]
        region=f"80,120,{w-160},{h-250}"
        url=c["images"][0]["service"][0]["@id"]+f"/{region}/full/0/default.jpg"
        dest=CACHE/(p+".jpg")
        if not dest.exists():
            data=urlopen(url,timeout=45).read()
            if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
                raise ValueError("Incomplete image")
            dest.write_bytes(data)
        log.append(dict(page=p,url=url,sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
    print(json.dumps(log,indent=2))
    (CACHE/"sources.json").write_text(json.dumps(log,indent=2)+"\n",encoding="utf-8")


def component_count(mask):
    """Count four-connected islands of at least four downsampled pixels."""
    remaining = set(zip(*np.nonzero(mask)))
    count = 0
    while remaining:
        stack = [remaining.pop()]
        size = 0
        while stack:
            y, x = stack.pop()
            size += 1
            for point in ((y-1,x), (y+1,x), (y,x-1), (y,x+1)):
                if point in remaining:
                    remaining.remove(point)
                    stack.append(point)
        count += size >= 4
    return count


def rail_counts(page, threshold):
    with Image.open(CACHE / (page + ".jpg")) as scan:
        rgb = scan.convert("RGB").resize((scan.width//4, scan.height//4), Image.Resampling.BOX)
    pixels = np.asarray(rgb, dtype=float)
    height, width = pixels.shape[:2]
    red = pixels[:,:,0] / np.maximum(pixels[:,:,1], 20) > threshold
    return [component_count(red[3:int(.86*height),int(lo*width):int(hi*width)])
            for lo, hi in ((.02,.20), (.74,.97))]


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true", help="Fetch missing current-facing scans")
    args = parser.parse_args()
    print(proposals())
    if args.collect:
        collect()
    for threshold in (1.65, 1.45):
        print(threshold, {p: rail_counts(p, threshold) for pair in PAIRS for p in pair})
