"""Build separately delivered phases for one reader. No answer-key input."""
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED, ZipInfo

from tools.e2384_photo_views import CREDIT, LOCATE, render_target, retain
from tools.full_witness_photo_draw import PRIVATE, stage
from coordinator_draw import canonical, digest

RENDER = "e2384-render-r01"
from directions import PREFLIGHT, CONTEXT, DETAIL

def archive(files):
    out=BytesIO()
    with ZipFile(out,"w") as z:
        for name,data in sorted(files.items()):
            item=ZipInfo(name,date_time=(2026,1,1,0,0,0))
            item.compress_type=ZIP_STORED
            z.writestr(item,data)
    return out.getvalue()


def reader_phases(schedule,images,credit=CREDIT):
    one={"TASK.txt":(CONTEXT+"\n"+credit+"\n").encode()}
    two={"TASK.txt":(DETAIL+"\n"+credit+"\n").encode()}
    instructions=[]
    aliases={}
    for row in schedule:
        ident=row["id"]
        field,strip=images[ident]
        # One neutral file per distinct context avoids duplicating large photos.
        alias=aliases.setdefault(digest(field),f"view{len(aliases)+1:03}.jpg")
        one[alias]=field
        instructions.append(dict(id=ident,view=alias,baseline=row["baseline"],ordinal=row["ordinal"]))
        two[ident+".jpg"]=strip
    one["items.json"]=canonical(instructions)
    two["items.json"]=canonical([row["id"] for row in schedule])
    return archive({"TASK.txt":PREFLIGHT.encode()}),archive(one),archive(two)


def build_target_phases():
    schedule=render_target()
    receipt,_=stage(RENDER,LOCATE,"RENDER_RECEIPT.json")
    frozen=(PRIVATE/"render_commitment.json").read_bytes()
    record=json.loads(receipt)
    if (record.get("transaction")!=RENDER or record.get("manifest_sha256")!=digest(frozen)
            or record.get("location_log_sha256")!=json.loads(frozen)["location_log_sha256"]):
        raise ValueError("Coordinator has not witnessed these location and render commitments")
    images={r["id"]:tuple((PRIVATE/phase/(r["id"]+".jpg")).read_bytes() for phase in ("context","detail")) for r in schedule}
    for entry in json.loads(frozen)["items"]:
        if entry["status"]=="located":
            a,b=images[entry["reader_id"]]
            if [digest(a),digest(b)]!=[entry["context_sha256"],entry["detail_sha256"]]:
                raise ValueError("Rendered bytes differ from the lodged commitment")
    for name,b in zip(("preflight.zip","context.zip","detail.zip"),reader_phases(schedule,images)):
        retain(PRIVATE/"reader_phases"/name,b)
