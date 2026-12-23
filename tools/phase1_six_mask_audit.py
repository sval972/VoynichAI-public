"""Retain the first crops and record local repairs or uncertainty before any reader sees them."""
from hashlib import sha256
from io import BytesIO
import json
from PIL import Image,ImageDraw
from tools.phase1_six_plants import HOME,keep

MASKS={
    705:[(0,0,216,38),(240,0,479,36)],
    1048:[(0,0,479,46)], # ink approaches the highest tip; retain the loss.
    1067:[(102,409,119,436)],
    677:[(118,10,131,34),(183,10,216,26)],
    1552:[(101,132,116,152)],
}
NOTES={
    1379:"Single linked block; complete outline and lower extremities visible.",
    1532:"Linked branch and trunk occupy one printed block. Natural cut ends belong to the depiction.",
    705:"Handwriting flanks the highest tip. Narrow gap retained; the original local linework is pale.",
    1067:"Separate marginal A removed in blank paper. Full illustrated contour retained.",
    1048:"Handwriting touches the central tip. The mask obscures part of the upper extremity; exclude.",
    1275:"Single linked block with separated caption; inspect the highest leaf and root extremities.",
    970:"One chapter figure contains a whole plant and several detached details. Subpart ownership is uncertain.",
    796:"Single linked block; outline and lower extremities visible.",
    1268:"Single linked block. Pale printing loses fine internal lines after stripping; limited resolution.",
    677:"Small caption remnants above the figure removed. Uppermost contour is close to the crop edge; uncertain.",
    1577:"One figure includes detached details and a branch. Subpart ownership is uncertain.",
    1552:"Isolated printed marginal letter removed; trunk and extremities retained.",
}


def build():
    bridge=json.loads((HOME/"crop_bridge.json").read_bytes())
    rows=[]
    for record in json.loads((HOME/"crop_custody.json").read_bytes()):
        n=record["scan"];name=bridge[str(n)]
        img=Image.open(HOME/"cards"/name).convert("L")
        assert img.size==(480,480)
        for box in MASKS.get(n,[]):ImageDraw.Draw(img).rectangle(box,fill=255)
        out=BytesIO();img.save(out,format="PNG");raw=out.getvalue();p=8
        while p<len(raw):
            assert raw[p+4:p+8] in (b"IHDR",b"IDAT",b"IEND")
            p+=12+int.from_bytes(raw[p:p+4],"big")
        assert p==len(raw)
        keep(HOME/"masked_v2"/name,raw)
        rows.append(dict(**record,mask_boxes=MASKS.get(n,[]),masked_sha256=sha256(raw).hexdigest(),
                         observation=NOTES[n],disposition="excluded overlap" if n==1048 else
                         "uncertain" if n in (705,970,1268,677,1577) else "technically available"))
    keep(HOME/"mask_audit.json",(json.dumps(rows,sort_keys=True,indent=2)+"\n").encode())


if __name__=="__main__":build()
