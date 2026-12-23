from pathlib import Path
from datetime import datetime,timezone
from itertools import product
import sys
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.glyph_controls import CLASSES,TRANSLATIONS,OFFSETS,TEXTURES,STROKES,REPS,render_control,features,score
O=Path('results/E136/v1');r=load('data/metadata/E136_preregistration.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
assert sha(r['protocol'])==r['sha256'];(O/'images').mkdir();(O/'templates').mkdir()
templates={};tm=[]
for c in CLASSES:
 im,recipe=render_control(c);p=O/'templates'/(c+'.png');im.save(p);templates[c]=features(im)[0];tm.append(dict(label=c,path=p.as_posix(),sha256=sha(p),recipe=recipe))
rows=[]
for index,(c,(dx,dy),off,tex,stroke) in enumerate(product(CLASSES,TRANSLATIONS,OFFSETS,TEXTURES,STROKES)):
 im,recipe=render_control(c,dx,dy,off,tex,stroke);p=O/'images'/f'control_{index:03d}.png';im.save(p);rows.append(dict(id=f'control_{index:03d}',truth=c,dx=dx,dy=dy,offset=off,texture=tex,stroke=stroke,recipe=recipe,path=p.as_posix(),sha256=sha(p),**score(im,templates)))
for off,tex in product(OFFSETS,TEXTURES):
 im,recipe=render_control('blank',offset=off,texture=tex);p=O/'images'/f'blank_{off}_{tex}.png';im.save(p);rows.append(dict(id=f'blank_{off}_{tex}',truth=None,dx=0,dy=0,offset=off,texture=tex,stroke='identity',recipe=recipe,path=p.as_posix(),sha256=sha(p),**score(im,templates)))
summary=dict(nonblank=360,blank=6,blank_rejected=sum(z['gate']['rejected'] for z in rows if z['truth'] is None),blank_false_assignments={rep:sum(z['representations'][rep]['choice'] is not None for z in rows if z['truth'] is None) for rep in REPS},nonblank_results={})
for rep in REPS:
 ns=[z for z in rows if z['truth'] is not None];summary['nonblank_results'][rep]=dict(correct=sum(z['representations'][rep]['choice']==z['truth'] for z in ns),wrong=sum(z['representations'][rep]['choice'] is not None and z['representations'][rep]['choice']!=z['truth'] for z in ns),rejected=sum(z['gate']['rejected'] for z in ns),ties=sum(z['representations'][rep]['tie'] for z in ns))
summary['primary_blank_safety_prediction_pass']=summary['blank_rejected']==6
conditions=[]
for rep in REPS:
 for field,values in [('offset',OFFSETS),('texture',TEXTURES),('stroke',STROKES)]:
  for value in values:
   ns=[z for z in rows if z['truth'] is not None and z[field]==value];conditions.append(dict(representation=rep,factor=field,value=value,n=len(ns),correct=sum(z['representations'][rep]['choice']==z['truth'] for z in ns)))
dump(O/'templates.json',tm);dump(O/'scores.json',rows);dump(O/'summary.json',summary);dump(O/'condition_summary.json',conditions)
panel=Image.new('RGB',(800,650),(250,250,250));d=ImageDraw.Draw(panel);d.text((10,8),'Known-answer abstract shapes / no Voynich labels',fill=(0,0,0));variants=[dict(),dict(dx=4),dict(texture=12),dict(stroke='dilate'),dict(stroke='erode')]
for i,c in enumerate(CLASSES):
 d.text((10,50+i*105),c,fill=(0,0,0))
 for j,kw in enumerate(variants):
  im,_=render_control(c,**kw);panel.paste(im.resize((80,80),Image.Resampling.NEAREST).convert('RGB'),(130+j*130,35+i*105))
d.text((10,480),'Blank controls: each pair constant / textured; noisy blanks are forced into shape classes',fill=(0,0,0))
for i,off in enumerate(OFFSETS):
 for j,tex in enumerate(TEXTURES):
  im,_=render_control('blank',offset=off,texture=tex);panel.paste(im.resize((80,80),Image.Resampling.NEAREST).convert('RGB'),(130+i*210+j*90,520))
panel.save(O/'known_answer_review.png');dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),synthetic_only=True,images=366,templates=4,total_bytes=sum(p.stat().st_size for p in O.rglob('*.png')),no_manuscript_access=True));print(summary)