"""Describe the single exposed same-word contrast on the two photographed prose sides."""
import json
from pathlib import Path
from statistics import median
from xml.etree import ElementTree as ET
from PIL import Image
from fr24432_layout_check import ROOT, OUT, first_gap_end


def measure():
    im = Image.open(ROOT/"btv1b52516597g_f597.jpg").convert("L")
    tree = ET.parse(ROOT/"btv1b52516597g_f597.xml")
    rows = []
    proof = Image.new("L",(660,5*115),255)
    for i,(column,ordinal) in enumerate([(1,6),(1,18),(2,5),(2,23),(2,28)]):
        lines = tree.findall(".//{*}TextBlock")[column-1].findall("{*}TextLine")
        l = lines[ordinal-1]
        base = list(map(int,l.get("BASELINE").split()))
        other = [(j,int(v.get("BASELINE").split()[1])) for j,v in enumerate(lines,1)
                 if j not in {5,6,18,23,28}]
        pitch = median(b-a for (j,a),(k,b) in zip(other,other[1:]) if k==j+1)
        x = int(l.get("HPOS"))-8
        y = int(l.get("VPOS"))
        start = first_gap_end(im,base,pitch,x)
        if start is not None:
            proof.paste(im.crop((x,y,start,y+105)),(0,i*115))
        # Exposed left-column bounding stroke at two off-target heights.
        # The right-column rule could not be traced in both off-target samples.
        rule = 1508+(base[1]-445)*(1397-1508)/(3760-445) if column==1 else None
        room = (rule-start)/pitch if rule is not None and start is not None else None
        rows.append(dict(column=column,line=ordinal,pitch=pitch,predicted_x=start,
                         ruling_x=rule,candidate_pitches=room))
        rows[-1]["prefix_contains_named_preceding_word"] = (column,ordinal) in {(1,6),(2,23),(2,28)}
        rows[-1]["measurable_fixed_room"] = room if rows[-1]["prefix_contains_named_preceding_word"] else None
        if (column,ordinal)==(1,18):
            # Exposed illustration only. The fixed attempt above remains a failure.
            # Prefixes stopped at x=621, 659 and 684. At the last stop the whole
            # preceding 'richi' and the following blank were visible.
            manual=next(x for x in range(684,730) if
                        sum(im.getpixel((x,y))<155 for y in range(1956,1991))>1)
            rows[-1]["exposed_prefix_only_onset"]=manual
            rows[-1]["exposed_pitches"]=(rule-manual)/pitch
    proof.save(Path("tmp/fr24432_exposed_prefixes.png"))
    return rows


if __name__=="__main__":
    rows=measure()
    (OUT/"exposed_pair.json").write_text(json.dumps(rows,indent=2)+"\n")
    print(rows)
