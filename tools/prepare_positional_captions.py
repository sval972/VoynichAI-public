"""Create invented panels with page-specific forms and a reusable two-page list."""
from pathlib import Path
import gzip
import hashlib
import json
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.calendar_caption_inventory import PAGES

base = ROOT/"results/preparation/20261123_positional_captions"
base.mkdir(parents=True,exist_ok=False)
rows = []
split = {}
for i,(page,n) in enumerate(PAGES.items()):
    g = page[:3]
    split.setdefault(g,dict(split="train",pages=[]))["pages"].append(page)
    for j in range(n):
        if i%2==0:
            value = 50+i+j
            word = chr(97+value//7) + chr(97+value%7) + "xx"
        else:
            word = chr(97+j%26)*(j+1)
        for source in ("IT","ZL"):
            rows.append(dict(folio_group=g,page=page,split="train",locus_type="Lz",source_id=source,
                             locus_id=f"{page}.{j+1}",alphabet="Eva-",invalid_locus=False,locator="@",
                             flags=[],strict_tokens=[word],boundaries=[],inline_annotations=[],
                             text_without_comments=word))
files = []
for name,raw in [("rows.gz",gzip.compress(b"\n".join(json.dumps(r).encode() for r in rows),mtime=0)),
                 ("split.json",json.dumps(split).encode())]:
    path = base/name
    path.write_bytes(raw)
    files.append([path.relative_to(ROOT).as_posix(),hashlib.sha256(raw).hexdigest()])
(base/"files.json").write_text(json.dumps(files))
