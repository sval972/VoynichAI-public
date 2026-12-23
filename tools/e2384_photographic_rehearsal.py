"""Eligible disjoint locator plus a mock coordinator-to-reader round. No target images."""
from io import BytesIO
from itertools import combinations
import json
from zipfile import ZipFile

from tools.e2384_photo_views import counting_path, physical_rows, render_log, source_url
from tools.e2384_reader_package import reader_phases
from tools.full_witness_photo_draw import FRAME
from tools.full_witness_photo_frame import DEST, ROOT
from coordinator_draw import canonical, digest
from render import context,detail
from response import parse
from verify_chain import envelope


def second_render(source,x,y):
    from PIL import Image,ImageDraw
    def jpeg(image):
        stream=BytesIO()
        image.info.clear()
        image.save(stream,format="JPEG",quality=92,subsampling=0,optimize=False,progressive=False)
        return stream.getvalue()
    image=Image.open(BytesIO(source)).convert("RGB")
    image.paste((230,230,230),(0,0,1800,3*image.height//100))
    first=jpeg(image)
    cut=Image.open(BytesIO(first)).crop((0,y-120,1800,y+72))
    ImageDraw.Draw(cut).polygon(((x-7,137),(x,123),(x+7,137)),(35,67,160))
    return first,jpeg(cut)


def frame_audit():
    assert digest(DEST.read_bytes())==FRAME
    frames=json.loads(DEST.read_bytes())
    tested={}
    for arm,items in frames.items():
        count=0
        for a,b in combinations((x["units"] for x in items),2):
            # Necessary and sufficient for two candidates to share any permitted root.
            k=max(0,max(len(a),len(b))-2)
            assert min(len(a),len(b))<k or a[:k]!=b[:k]
            count+=1
        tested[arm]=count
    return tested


def mock_return(name,parent,original,filename):
    inputs=b"synthetic-input",b"synthetic-prompt"
    request=dict(id=name,parent_id=parent,stage="mock",expected_filename=filename,packet_sha256=digest(inputs[0]),prompt_sha256=digest(inputs[1]))
    claim=dict(id=name,claim_token="toy")
    ret=dict(claim,filename=filename,result_sha256=digest(original),packet_sha256=request["packet_sha256"],prompt_sha256=request["prompt_sha256"])
    return envelope(name,parent,"mock",filename,request,claim,ret,*inputs,original)


def rehearse():
    assert source_url("f2r","f2","train").endswith("/336,188,2019,3394/1800,/0/default.jpg")
    rows=physical_rows("f2","f2r","train")
    path=counting_path(rows,1)
    assert path==[dict(body=True,count=6)] and counting_path(rows,6) is None
    im=(ROOT/"cache/e2384-f2r-safe-1800.jpg").read_bytes()
    field=context(im)
    items=[dict(id="P007",view="V003",ordinal=3,path=path),dict(id="P008",view="V003",ordinal=1,path=None)]
    found=dict(id="P007",status="located",origin="uppermost prose baseline",count_path="left to third of six",
               ordinal=3,x=552,y=337,reason="")
    fail=dict(id="P008",status="failed",origin="",count_path="",ordinal=1,x=None,y=None,reason="conflicting counts")
    log=dict(identity="mock isolation declaration for disjoint rehearsal",exposure="worker previously saw this control",
             session="mock",unexpected_material=False,exposure_doubt=False,prior_project_role=False,saw_prohibited_source=False,items=[found,fail])
    raw=mock_return("mock-location","mock-draw",canonical(log),"LOCATION.json")
    schedule,images,entries=render_log(items,json.loads(raw),lambda _:field)
    assert len(schedule)==1 and entries[1]==dict(id="P008",status="failed")
    assert images["R001"]==second_render(im,552,337)
    (ROOT/"cache/e2384-disjoint-detail.jpg").write_bytes(images["R001"][1])
    manifest=canonical(dict(location_log_sha256=digest(raw),items=entries))
    seal=canonical(dict(manifest_sha256=digest(manifest),location_log_sha256=digest(raw)))
    assert json.loads(mock_return("mock-render","mock-location",seal,"RENDER_RECEIPT.json"))["manifest_sha256"]==digest(manifest)
    blind=reader_phases(schedule,images)
    assert blind==reader_phases(schedule,images)
    names=[]
    for bundle,expected in zip(blind,[{"TASK.txt"},{"TASK.txt","items.json","view001.jpg"},{"TASK.txt","items.json","R001.jpg"}]):
        with ZipFile(BytesIO(bundle)) as z:
            assert set(z.namelist())==expected
            names.append(sorted(expected))
            for n in z.namelist():
                from PIL import Image
                if n.endswith(".jpg"):
                    img=Image.open(BytesIO(z.read(n)))
                    assert not img.getexif() and not any(k in img.info for k in ("comment","icc_profile"))
                else:
                    assert all(secret not in z.read(n) for secret in [b"f2r",b"P007",b"V003",b"group_count\":6",b"located\"",b"frame_sha256"])
    missing=parse([],[],schedule)
    assert missing==[dict(id="R001",eligible=False,reading=None)]
    return dict(frame_pairs=frame_audit(),original_sha256=digest(im),context_sha256=digest(field),
                strip_sha256=entries[0]["detail_sha256"],phase_sha256=[digest(b) for b in blind],
                phase_members=names,unobtainable_kept=1,missing_reply_uncorroborated=True)


if __name__=="__main__":
    print(json.dumps(rehearse(),indent=2))
