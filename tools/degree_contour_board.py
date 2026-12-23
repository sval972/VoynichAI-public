"""Public-domain historical scenes only, at a fixed 64-pixel whole-scene scale."""
from hashlib import sha256
import json
from pathlib import Path
import random
from PIL import Image,ImageDraw
from tools.degree_picture_visibility import SOURCE,STARTS,geometry_template,scenes

OUT=Path("results/preparation/20261203_degree_masks")
BOARDS=Path("tmp/contour_cards")
def main():
    OUT.mkdir(exist_ok=True,parents=True)
    BOARDS.mkdir(exist_ok=True,parents=True)
    records=[]
    template=geometry_template()
    for sign,start in STARTS.items():
        degree=0
        for offset in range(8):
            page=start+offset
            for box,scene in scenes(page,offset==0,template):
                degree+=1
                # Trim the chart rim on every scene. One building carries lettering
                # on a signboard inside the drawing. Cover the inscription there.
                w,h=scene.size
                if sign=="Sagittarius" and degree==29:
                    ImageDraw.Draw(scene).rectangle((.26*w,.10*h,.72*w,.34*h),fill="white")
                scene=scene.crop((2,round(h*.09),w-2,h-2)).convert("L").resize((64,64),Image.Resampling.LANCZOS)
                records.append((dict(sign=sign,degree=degree,page=page,source_box=box,
                    pixel_sha256=sha256(scene.tobytes()).hexdigest()),scene))
        assert degree==30
    rng=random.Random(3891275);rng.shuffle(records)
    ids=rng.sample(range(101,990),len(records))
    for batch in range(4):
        board=Image.new("L",(8*80,4*82),255)
        for pos,(r,im) in enumerate(records[batch*30:(batch+1)*30]):
            i=batch*30+pos
            x,y=pos%8*80,pos//8*82
            board.paste(im,(x,y+16))
            r["card"]=ids[i]
            ImageDraw.Draw(board).text((x,y),str(ids[i]),fill=0)
        board.save(BOARDS/f"cards_{batch+1}.png")
    (OUT/"external_custody.json").write_text(json.dumps([r for r,_ in records],indent=1)+"\n")
if __name__=="__main__":main()
