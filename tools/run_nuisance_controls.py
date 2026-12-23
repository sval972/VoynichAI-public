from pathlib import Path
from datetime import datetime,timezone
from itertools import product
import sys
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.nuisance_controls import ANGLES,SHEARS,BLURS,CONTRASTS,TEXTURES,SLOPES,render_nuisance
from src.imaging.glyph_controls import CLASSES,features,decision
from src.imaging.line_support import otsu_foreground
from src.imaging.normalization_controls import normalize_support
O=Path('results/E139/v1');r=load('data/metadata/E139_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
(O/'images').mkdir();cutoffs=load('results/E138/v1/summary.json');ts={'old':{},'aspect':{}}
for t in load('results/E136/v1/templates.json'):
 im=Image.open(t['path']);ts['old'][t['label']]=features(im)[0]['centered-binary'];ts['aspect'][t['label']]=normalize_support(otsu_foreground(im)[0])
recipes=list(product(CLASSES,ANGLES,SHEARS,BLURS,CONTRASTS,TEXTURES,SLOPES))+[('blank',0,0,0,140,texture,slope) for texture,slope in product(TEXTURES,(0,24,60))];rows=[]
for i,(c,angle,shear,blur,contrast,texture,slope) in enumerate(recipes):
 im,recipe=render_nuisance(c,angle,shear,blur,contrast,texture,slope);p=O/'images'/f'nuisance_{i:03d}.png';im.save(p);f,gate=features(im);vectors={'old':f['centered-binary'],'aspect':normalize_support(otsu_foreground(im)[0])};arms={}
 for arm,vec in vectors.items():
  ds=[float(np.mean((vec-ts[arm][cl])**2)) for cl in CLASSES];d=decision(ds,gate['rejected']);accepted=d['choice'] is not None and min(ds)<=cutoffs[arm]['tau'];arms[arm]=dict(distances=ds,tau=cutoffs[arm]['tau'],nearest_distance=min(ds),accepted=accepted,accepted_choice=d['choice'] if accepted else None,**d)
 rows.append(dict(id=f'nuisance_{i:03d}',truth=None if c=='blank' else c,angle=angle,shear=shear,blur=blur,contrast=contrast,texture=texture,slope=slope,recipe=recipe,path=p.as_posix(),sha256=sha(p),gate=gate,arms=arms))
summary={};slices=[]
for arm in ts:
 ns=[z for z in rows if z['truth'] is not None];bs=[z for z in rows if z['truth'] is None];correct=sum(z['arms'][arm]['accepted_choice']==z['truth'] for z in ns);wrong=sum(z['arms'][arm]['accepted'] and z['arms'][arm]['accepted_choice']!=z['truth'] for z in ns);reject=sum(not z['arms'][arm]['accepted'] for z in ns);blankrej=sum(not z['arms'][arm]['accepted'] for z in bs);summary[arm]=dict(known_n=864,correctly_accepted=correct,wrongly_accepted=wrong,rejected_or_tied=reject,correct_acceptance_fraction=correct/864,blank_n=6,blank_rejected=blankrej,primary_transport_prediction_pass=correct>=.9*864 and blankrej==6)
 for field in ['truth','angle','shear','blur','contrast','texture','slope']:
  for value in sorted({z[field] for z in ns}):
   g=[z for z in ns if z[field]==value];slices.append(dict(arm=arm,factor=field,value=value,n=len(g),correct=sum(z['arms'][arm]['accepted_choice']==z['truth'] for z in g),wrong=sum(z['arms'][arm]['accepted'] and z['arms'][arm]['accepted_choice']!=z['truth'] for z in g),rejected=sum(not z['arms'][arm]['accepted'] for z in g)))
prior_images={z['sha256'] for z in load('results/E136/v1/scores.json')};duplicate=sum(z['sha256'] in prior_images for z in rows)
dump(O/'scores.json',rows);dump(O/'summary.json',summary);dump(O/'factor_summary.json',slices);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),synthetic_only=True,new_grid_images=870,baseline_pixel_hash_duplicates_of_E136=duplicate,templates_and_cutoffs_frozen=True,total_png_bytes=sum(p.stat().st_size for p in (O/'images').iterdir()),joint_primary_prediction_pass=all(z['primary_transport_prediction_pass'] for z in summary.values())))
panel=Image.new('RGB',(760,500),(250,250,250));d=ImageDraw.Draw(panel);d.text((10,8),'Frozen visual transport / original baseline, rotate, shear, blur, low contrast + sloping texture',fill=(0,0,0));variants=[dict(),dict(angle=10),dict(shear=.12),dict(blur=.8),dict(contrast=40,texture=12,slope=24)]
for i,c in enumerate(CLASSES):
 d.text((10,65+i*105),c,fill=(0,0,0))
 for j,kw in enumerate(variants):im,_=render_nuisance(c,**kw);panel.paste(im.resize((80,80),Image.Resampling.NEAREST).convert('RGB'),(140+j*120,35+i*105))
panel.save(O/'nuisance_review.png');print(dict(summary=summary,baseline_duplicate_images=duplicate))