"""Exposed documentary check on actual print, additional to the frozen French test."""
from hashlib import sha256
import json
import re
from xml.etree import ElementTree as ET

from tools.carryover_calibration import OUT, Association, results, units
from tools.cordus_print_control import BLOCKS,CACHE


def lines(page):
    return [[units(w) for w in re.findall(r"[^\W\d_]+","".join(n.itertext()))]
            for n in ET.parse(CACHE/f"page{page}.html").iter() if n.get("class")=="ocr_line"]


def run():
    cache={p:lines(p) for p in [81,*range(212,217)]}
    model=Association(line for recipe in BLOCKS for page,a,b in recipe for line in cache[page][a:b+1])
    # Manual physical check of upright print between italic indication headings.
    # Include singleton/doubleton series; they cannot yield an interior seam.
    spans=[(3,3),(6,11),(13,13),(15,16),(20,30),(32,33)]
    runs=[cache[81][i:j+1] for i,j in spans]
    res=results({"printed_53":runs},model)
    res.update(hocr_sha256={str(p):sha256((CACHE/f"page{p}.html").read_bytes()).hexdigest() for p in cache},
               item_spans=spans,items=sum(map(len,runs)),fit_pairs=model.pairs.total())
    return res


if __name__=="__main__":
    (OUT/"cordus.json").write_text(json.dumps(run(),indent=2)+"\n",encoding="utf8")
