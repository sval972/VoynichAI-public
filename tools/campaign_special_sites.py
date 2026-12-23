"""Retain the two distinct special atlas sites and their guarded documentary records."""
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from urllib.request import urlopen

from src.statistics.campaign_books import ROOT
from tools.campaign_atlas_images import safe_label
from tools.campaign_known_book import save


def main():
    metadata=ROOT/"data/metadata"
    manifest=json.loads((metadata/"folio_split.json").read_bytes())
    canvases=json.loads((metadata/"yale_canvases.json").read_bytes())["canvases"]
    folder=ROOT/"data/images/E2360"
    roles={"57v":"ring diagram","116v":"marginalia"}
    result={}
    with sqlite3.connect((ROOT/"data/processed/corpus.sqlite3").as_uri()+"?mode=ro",uri=True) as db:
        for label,role in roles.items():
            group="f"+label[:-1]
            page="f"+label
            if not safe_label(label,manifest):
                raise ValueError("Sealed or unknown site")
            c,=[c for c in canvases if c["label"]["none"]==[label]]
            service=c["images"][0]["service"][0]["@id"]
            url=service+"/full/1400,/0/default.jpg"
            file=folder/(service.split("/")[-1]+".jpg")
            if not file.exists():
                with urlopen(url,timeout=25) as response:
                    data=response.read()
                if data[:2]!=b"\xff\xd8" or data[-2:]!=b"\xff\xd9":
                    raise ValueError("Incomplete JPEG")
                file.write_bytes(data)
            doc=[]
            for (raw,) in db.execute("""SELECT record_json FROM loci WHERE folio_group=? AND
                      page=? AND split=? ORDER BY source_id,locus_id""",(group,page,manifest[group]["split"])):
                r=json.loads(raw)
                doc.append({k:r[k] for k in ("source_id","source_sha256","locus_id","locus_type","locator",
                       "raw_text","flags","alternatives","boundaries","source_line_start","source_line_end")})
            result[page]=dict(role=role,group=group,split=manifest[group]["split"],image_url=url,
                      canvas=c["canvas_id"],file=file.name,image_sha256=sha256(file.read_bytes()).hexdigest(),
                      witnesses=doc)
    save(ROOT/"results/E2360/special_sites.json",result)
    for page,r in result.items():
        print(page,r["image_sha256"],len(r["witnesses"]),sorted({w["locus_type"] for w in r["witnesses"]}))


if __name__=="__main__":
    main()
