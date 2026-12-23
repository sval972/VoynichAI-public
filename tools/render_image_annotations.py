from pathlib import Path
from datetime import datetime,timezone
import sys
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.annotation import validate_annotation,region_local_box
O=Path('results/E135/v1');lock=load(O/'annotation_lock.json');assert sha(lock['path'])==lock['sha256'];docs=load(lock['path']);colors={'target-line-vicinity':(30,30,30),'neighbor-line-contamination':(220,80,20),'drawing-interruption':(25,70,220),'uncertain-boundary-vicinity':(180,20,160),'clipping-uncertainty':(20,140,90)}
manifest=[];panels=[]
for a in docs:
 assert validate_annotation(a);im=Image.open(a['source']['path']);assert sha(a['source']['path'])==a['source']['sha256'];b=a['crop']['box'];crop=im.crop(b).convert('RGB');d=ImageDraw.Draw(crop)
 for region in a['regions']:
  x0,y0,x1,y1=region_local_box(region,a['crop']);d.rectangle([x0,y0,x1-1,y1-1],outline=colors[region['role']],width=2)
 panel=Image.new('RGB',(max(1250,crop.width),crop.height+120),(250,250,250));d=ImageDraw.Draw(panel);d.text((8,5),a['crop']['locus_id']+' / PROVISIONAL broad regions; overlapping marks retained; NOT OCR truth',fill=(0,0,0));panel.paste(crop,(0,30));y=crop.height+40
 for w in a['witnesses']:
  d.text((8,y),w['source_id']+': '+w['raw_source_lines'],fill=(0,0,0));y+=22
 d.text((8,y),'Orange=neighbor ink; Blue=drawing; Magenta=uncertain boundary vicinity; Green=clipping uncertainty',fill=(0,0,0))
 out=O/(a['crop']['id']+'_annotation.png');panel.save(out);panels.append(panel);manifest.append(dict(id=a['crop']['id'],path=out.as_posix(),sha256=sha(out),dimensions=list(panel.size),annotation_sha256=lock['sha256'],source_sha256=a['source']['sha256'],created_utc=datetime.now(timezone.utc).isoformat()))
combined=Image.new('RGB',(max(p.width for p in panels),sum(p.height for p in panels)),(250,250,250));y=0
for p in panels:combined.paste(p,(0,y));y+=p.height
combined.save(O/'annotation_review.png');dump(O/'render_manifest.json',manifest);print(manifest)