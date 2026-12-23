from pathlib import Path
from datetime import datetime,timezone
import sys
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.glyph_controls import features,decision,CLASSES
from src.imaging.line_support import otsu_foreground
from src.imaging.normalization_controls import UNKNOWN,unknown_control,normalize_support
O=Path('results/E137/v1');r=load('data/metadata/E137_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
(O/'unknown').mkdir();oldtemplates={};newtemplates={}
for t in load('results/E136/v1/templates.json'):
 im=Image.open(t['path']);oldtemplates[t['label']]=features(im)[0]['centered-binary'];newtemplates[t['label']]=normalize_support(otsu_foreground(im)[0])
rows=[];panel=Image.new('RGB',(650,680),(250,250,250));d=ImageDraw.Draw(panel);d.text((10,8),'Unknown shapes / original | independent-axis resize | aspect preserved',fill=(0,0,0))
for i,c in enumerate(UNKNOWN):
 im=unknown_control(c);p=O/'unknown'/(c+'.png');im.save(p);f,t,deg=otsu_foreground(im);old,gate=features(im);old=old['centered-binary'];new=normalize_support(f);arms={}
 for name,vec,ts in [('old',old,oldtemplates),('aspect',new,newtemplates)]:
  dist=[float(np.mean((vec-ts[cl])**2)) for cl in CLASSES];arms[name]=dict(distances=dist,minimum_distance=min(dist),**decision(dist,gate['rejected']));ip=O/'unknown'/(c+'_'+name+'.png');Image.fromarray((vec*255).astype(np.uint8)).save(ip)
 ys,xs=np.nonzero(f);rows.append(dict(label=c,truth_outside_reference_classes=True,path=p.as_posix(),sha256=sha(p),source_bbox=[int(min(xs)),int(min(ys)),int(max(xs)+1),int(max(ys)+1)],foreground_pixels=int(f.sum()),gate=gate,arms=arms))
 d.text((10,45+i*125),c,fill=(0,0,0))
 for j,img in enumerate([im,Image.fromarray((old*255).astype(np.uint8)),Image.fromarray((new*255).astype(np.uint8))]):panel.paste(img.resize((96,96),Image.Resampling.NEAREST).convert('RGB'),(230+j*130,28+i*125))
 d.text((230,128+i*125),'old='+str(arms['old']['choice'])+' / new='+str(arms['aspect']['choice']),fill=(0,0,0))
replay=[]
for z in load('results/E136/v1/scores.json'):
 if z['truth'] is None:continue
 im=Image.open(z['path']);f,t,deg=otsu_foreground(im);vec=normalize_support(f);dist=[float(np.mean((vec-newtemplates[cl])**2)) for cl in CLASSES];replay.append(dict(id=z['id'],source_path=z['path'],source_sha256=sha(z['path']),truth=z['truth'],distances=dist,**decision(dist,z['gate']['rejected'])))
summary=dict(unknown_controls=5,old_exact_collisions=sum(min(z['arms']['old']['distances'])==0 for z in rows),aspect_exact_collisions=sum(min(z['arms']['aspect']['distances'])==0 for z in rows),old_false_known_assignments=sum(z['arms']['old']['choice'] is not None for z in rows),aspect_false_known_assignments=sum(z['arms']['aspect']['choice'] is not None for z in rows),primary_counterexample_prediction_pass=any(min(z['arms']['old']['distances'])==0 and not z['gate']['rejected'] for z in rows),adaptive_known_replay_n=360,aspect_correct=sum(z['choice']==z['truth'] for z in replay),aspect_wrong=sum(z['choice'] is not None and z['choice']!=z['truth'] for z in replay),aspect_rejected_or_tied=sum(z['choice'] is None for z in replay),unknown_rejection_solved=False)
dump(O/'unknown_scores.json',rows);dump(O/'adaptive_replay.json',replay);dump(O/'summary.json',summary);panel.save(O/'collision_review.png');dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),synthetic_only=True,new_images=5,adaptive_replay=True,no_manuscript_access=True));print(summary)