from pathlib import Path
from datetime import datetime,timezone
import sys
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.line_support import crop_exact,otsu_foreground,segment_columns,source_intervals
O=Path('results/E134/v1');r=load('data/metadata/E134_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
rows=[];crop_records=[];views=[];ledger=load('results/E123/v1/page_line_ledger.json')
for t in r['targets']:
 im=Image.open(t['source']);crop=crop_exact(im,t['box']);out=O/(t['id']+'.png');crop.save(out)
 f,threshold,degenerate=otsu_foreground(crop);mask=Image.fromarray((f.astype(np.uint8)*255));mp=O/(t['id']+'_foreground.png');mask.save(mp)
 crop_records.append(dict(**t,source_dimensions=list(im.size),source_sha256=sha(t['source']),crop_path=out.as_posix(),crop_sha256=sha(out),mask_path=mp.as_posix(),mask_sha256=sha(mp),otsu_threshold=threshold,degenerate=degenerate,created_utc=datetime.now(timezone.utc).isoformat()))
 for g in r['gap_cutoffs']:
  result=segment_columns(f,min_pixels=r['min_pixels'],min_gap=g)
  rows.append(dict(id=t['id'],locus_id=t['locus_id'],gap=g,otsu_threshold=threshold,ink_pixels=int(f.sum()),foreground_fraction=float(f.mean()),**result,source_segments=source_intervals(result['segments'],t['box'])))
 overlay=crop.convert('RGB');draw=ImageDraw.Draw(overlay);chosen=rows[-2]
 for a,b in chosen['separators']:draw.rectangle([a,0,b-1,crop.height-1],outline=(220,25,25),width=2)
 op=O/(t['id']+'_gap12_overlay.png');overlay.save(op);views.append(overlay)
 matching=[x for x in ledger if x['locus_id']==t['locus_id']]
 dump(O/(t['id']+'_witnesses.json'),matching)
dump(O/'crop_manifest.json',crop_records);dump(O/'profiles.json',rows)
panel=Image.new('RGB',(max(im.width for im in views),sum(im.height+36 for im in views)),(250,250,250));d=ImageDraw.Draw(panel);y=0
for t,im in zip(r['targets'],views):
 d.text((10,y+8),t['id']+' / gap>=12px / red boxes are candidate blank runs, not verified spaces',fill=(0,0,0));panel.paste(im,(0,y+36));y+=im.height+36
panel.save(O/'fixed_line_review.png')
dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),training_only=True,lines=3,gap_variants=9,new_downloads=False,new_model_fit=False,phonetic_labels=False,final_native_test_used=False))
print([dict(id=z['id'],gap=z['gap'],segments=len(z['segments']),threshold=z['otsu_threshold']) for z in rows])