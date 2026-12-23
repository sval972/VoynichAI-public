"""Bounded geometry check on four Gallica witnesses in the Stutzmann edition."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import numpy as np

from PIL import Image
from tools.psautier_room_inventory import INPUT, ID, clean_xml, expanded, inventory
from tools.psautier_room_member import Source

OUT = Path("tmp/psautier-room")
PLAN = Path("results/feasibility/psautier_ruling_frame.json")
PAIRS = ((0, 1), (3, 4))


def rect(zone):
    return tuple(int(zone.get(k)) for k in ("ulx", "uly", "lrx", "lry"))


def metadata(doc):
    verses, refs, _ = inventory(doc)
    surfaces = {}
    widths = defaultdict(list)
    for surface in doc.iter("surface"):
        page = surface.find("zone")
        for column in page.findall("zone"):
            lines = [line for line in column.findall("zone") if line.get("type") == "line"]
            for line in lines:
                words = [w for w in line.findall("zone") if w.get("type") == "word"]
                surfaces[line.get(ID)] = (surface.find("graphic").get("url"), rect(page),
                                          rect(column), [rect(x) for x in lines], words)
    lookup = {e.get(ID):e for e in doc.iter("zone")}
    positions = {}
    for w in doc.find(".//body").iter("w"):
        z = lookup.get(w.get("facs", "").lstrip("#"))
        if z is not None and z.get("type") == "word":
            positions[z.get(ID)] = (expanded(w).strip().casefold(), w.find(".//abbr") is None)
    for line_id, (_, _, _, _, words) in surfaces.items():
        for w in words:
            value, full = positions.get(w.get(ID), ("", False))
            if full and line_id.removeprefix("zone-") in refs.get(value, set()):
                widths[value].append((line_id,rect(w)[2]-rect(w)[0]))
    def location(token, with_pitch=False):
        line, word, _, _, ordinal = token
        lid = "zone-" + line
        image, page, column, bands, words = surfaces[lid]
        # Require agreement between physical word-box order and editorial rank.
        boxes = sorted(words, key=lambda z:rect(z)[0])
        if ordinal >= len(boxes) or positions.get(boxes[ordinal].get(ID), ("",))[0] != word:
            return None
        x, y, _, bottom = rect(boxes[ordinal])
        site = dict(image=image, page=page, column=column, lines=bands, x=x, y=y,
                    bottom=bottom, ordinal=ordinal+1, line_id=lid,
                    widths=[width for key,width in widths[word] if key!=lid and width>0])
        if with_pitch:
            def pitch_bounds(line_key):
                # Median vertical centers of neighboring annotated lines in
                # this physical column. Retain the IQR to show scale variation.
                boxes = surfaces[line_key][3]
                centers = sorted((b[1]+b[3])/2 for b in boxes)
                delta = np.diff(centers)
                return np.quantile(delta,[.25,.75]) if len(delta)>=3 and min(delta)>0 else None
            query_pitch = pitch_bounds(lid)
            converted = []
            for key,width in widths[word]:
                if key == lid or width <= 0:
                    continue
                ref_pitch = pitch_bounds(key)
                if query_pitch is None or ref_pitch is None:
                    converted.append(None)
                else:
                    converted.append([round(width*query_pitch[0]/ref_pitch[1],1),
                                      round(width*query_pitch[1]/ref_pitch[0],1)])
            site["widths_at_query_pitch_px"] = converted
        return site
    return verses, refs, location


def frame(with_pitch=False):
    docs = [d for d in clean_xml(INPUT).iter("TEI") if d.find(".//body") is not None]
    plan = []
    for i,j in PAIRS:
        sides = [metadata(docs[k]) for k in (i,j)]
        slots = defaultdict(list)
        for verse in sides[0][0].keys() & sides[1][0].keys():
            a,b = [v[verse] for v,_,_ in sides]
            if [t[1] for t in a] != [t[1] for t in b] or any(t[3] for t in a+b):
                continue
            for n,(x,y) in enumerate(zip(a,b),1):
                if not (x[2] and y[2]) or (x[4]==0)==(y[4]==0):
                    continue
                if all(ref[t[1]]-{t[0]} for t,(_,ref,_) in zip((x,y),sides)):
                    slots[x[4]==0].append((-max(x[4],y[4]),int(verse.split(":")[-1]),n,x,y))
        for direction in (True,False):
            _,verse,n,x,y = min(slots[direction])
            for k,token,side in zip((i,j),(x,y),sides):
                plan.append(dict(witness=k,verse=verse,rank=n,site=side[2](token,with_pitch)))
    return plan


def acquire(plan):
    images = {r["site"]["image"] for r in plan if r["site"]}
    with ZipFile(Source()) as archive:
        for filename in sorted(images):
            path = OUT / filename
            data = archive.read("img/"+filename)
            path.write_bytes(data)
            print(filename, len(data), sha256(data).hexdigest())


def pictures(plan):
    for n,row in enumerate(plan):
        s = row["site"]
        if not s:
            continue
        original = Image.open(OUT/s["image"]).convert("RGB")
        # Edition's lower-right coordinates are inclusive pixel indices.
        assert original.size == tuple(x+1 for x in s["page"][2:])
        # Only interlinear parchment between known line boxes. Never reveal a
        # target word or introduce a vertical edge at a word-box coordinate.
        lines = sorted(s["lines"],key=lambda b:b[1])
        width = s["column"][2]-s["column"][0]
        right = s["column"][2]
        half = max(80,round(width*0.23))
        left = max(0,right-half)
        end = min(original.width,right+half)
        center = (s["y"]+s["bottom"])//2
        top = max(lines[0][1],center-2*half)
        bottom = min(lines[-1][3],center+2*half)
        img = Image.new("RGB",(end-left,bottom-top),(150,150,150))
        for a,b in zip(lines,lines[1:]):
            y1,y2 = max(top,a[3]+4), min(bottom,b[1]-4)
            if y2>y1:
                img.paste(original.crop((left,y1,end,y2)),(0,y1-top))
        img.save(OUT/f"margin-{n}.png")
        # Some annotated line boxes overlap; others omit interleaved writing.
        # Independently inspect vertical traces on either side of the locus.
        # Collapse each half-line-height horizontal band to its vertical median,
        # excluding the entire focal baseline and one extra height either side.
        # The resulting profile retains no legible spelling or real line end.
        height = s["bottom"] - s["y"] + 1
        band = max(16,height//2)
        top = max(0,center-8*height)
        bottom = min(original.height,center+8*height)
        profile = Image.new("RGB",(end-left,bottom-top),(150,150,150))
        for y in range(top,bottom-band+1,band):
            if y < s["bottom"]+height and y+band > s["y"]-height:
                continue
            pixels = np.asarray(original.crop((left,y,end,y+band)))
            stripe = np.median(pixels,axis=0).astype(np.uint8)[None,:,:]
            profile.paste(Image.fromarray(stripe).resize((end-left,band)),(0,y-top))
        profile.save(OUT/f"trace-{n}.png")
        print(n,left,top,end,bottom)


if __name__ == "__main__":
    if sys.argv[1:] == ["frame"]:
        PLAN.write_text(json.dumps(frame(),indent=2)+"\n")
    elif sys.argv[1:] == ["pictures"]:
        pictures(json.loads(PLAN.read_bytes()))
    elif sys.argv[1:] == ["acquire"]:
        acquire(json.loads(PLAN.read_bytes()))
    elif sys.argv[1:] == ["scale"]:
        original = json.loads(PLAN.read_bytes())
        rows = frame(with_pitch=True)
        scale = [r["site"].pop("widths_at_query_pitch_px") if r["site"] else None for r in rows]
        assert json.loads(json.dumps(rows)) == original
        print(json.dumps(scale,indent=2))
