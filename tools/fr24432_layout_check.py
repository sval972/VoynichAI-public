"""Check an onset locator using only a prefix of each historical image row."""
import json
from collections import Counter
from pathlib import Path
from statistics import median
from xml.etree import ElementTree as ET
from PIL import Image

ROOT = Path("literature/sources/fr24432")
OUT = Path("results/feasibility/fr24432")
# Exposed visual onset intervals on strips whose left edge was HPOS minus 8.
REFERENCES = {125: [(103,112),(278,289),(125,134),(98,106)],
              597: [(99,108),(321,333),(185,198),(105,118)]}

def first_gap_end(image, baseline, pitch, left):
    x0,y0,x1,y1 = baseline
    seen = quiet = 0
    for x in range(left, min(image.width,left+int(6*pitch))):
        base = y0 + (x-x0)*(y1-y0)/(x1-x0)
        ink = sum(image.getpixel((x,y)) < 155 for y in
                  range(round(base-.48*pitch),round(base-.06*pitch)))
        if ink > 1:
            if quiet >= .14*pitch:
                return x
            seen += 1
            quiet = 0
        elif seen >= 3:
            quiet += 1
    return None

def check():
    rows, boxes = [], {}
    for view in (125,597,706):
        stem = f"btv1b52516597g_f{view}"
        tree = ET.parse(ROOT/(stem+".xml"))
        lines = tree.findall(".//{*}TextLine")
        keys = ("HPOS","VPOS","WIDTH","HEIGHT")
        counts = Counter()
        for line in lines:
            strings = line.findall("{*}String")
            counts["lines"] += 1
            counts["single_line_box"] += (len(strings)==1 and
                all(strings[0].get(k)==line.get(k) for k in keys))
            counts["multiple_words"] += any(len(s.get("CONTENT","").split())>1 for s in strings)
            counts["glyph_boxes"] += len(line.findall(".//{*}Glyph"))
        boxes[view] = counts
        if view not in REFERENCES:
            continue
        col = tree.find(".//{*}TextBlock").findall("{*}TextLine")
        baselines = [list(map(int,l.get("BASELINE").split())) for l in col]
        pitch = median(b[1]-a[1] for a,b in zip(baselines[4:],baselines[5:]))
        image = Image.open(ROOT/(stem+".jpg")).convert("L")
        for i,(lo,hi) in enumerate(REFERENCES[view]):
            left = int(col[i].get("HPOS"))-8
            x = first_gap_end(image,baselines[i],pitch,left)
            rel = None if x is None else x-left
            rows.append(dict(view=view,column=1,line=i+1,pitch=pitch,reference=[lo,hi],
                        measured=rel,within_tolerance=rel is not None and lo-.1*pitch<=rel<=hi+.1*pitch))
    return dict(boxes=boxes,controls=rows)

if __name__ == "__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    result = check()
    (OUT/"layout.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)
