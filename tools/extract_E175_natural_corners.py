"""Phase 1 only: exact source crops; no reader features, logits or outputs."""
from pathlib import Path
from datetime import datetime,timezone
import sys,hashlib,time
from PIL import Image,ImageDraw
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.page_corner_controls import corner_boxes

O=Path('results/E175/v1');r=load('data/metadata/E175_preregistration.json');assert not (O/'crop_manifest.json').exists() and not (O/'outputs.jsonl').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
started=time.perf_counter();(O/'corner_crops').mkdir();(O/'positive_crops').mkdir();manifest=[];positives=[];training=load('results/E172/v1/training_manifest.json');sources=load('results/E160/v1/acquired_sources.json');assert len(sources)==4 and all(z['role']=='FIT' for z in sources)
sheet=Image.new('RGB',(800,896),'white');draw=ImageDraw.Draw(sheet)
for row,source in enumerate(sources):
 g=source['source_id']
 with Image.open(source['JPEG']['path']) as image:
  image=image.convert('RGB');w,h=image.size
  for col,(name,box) in enumerate(corner_boxes(w,h)):
   crop=image.crop(box);p=O/'corner_crops'/(g+'_'+name+'.png');crop.save(p);record=dict(key='corner:'+g+':'+name,source=g,role='FIT_candidate_corner',name=name,source_path=source['JPEG']['path'],source_sha256=sha(source['JPEG']['path']),source_dimensions=[w,h],box=box,crop_path=p.as_posix(),crop_sha256=sha(p),RGB_pixel_sha256=hashlib.sha256(np.asarray(crop).tobytes()).hexdigest(),reference_kind='empty_hypothesis_not_gold');manifest.append(record);sheet.paste(crop,(col*200+4,row*224+28));draw.text((col*200+4,row*224+8),g+' '+name,fill='black')
  first=next(z for z in training if z['source']==g);c=load(f'results/E160/v1/{g}/line_contract.json')[first['index']];assert c['index']==first['index'];crop=image.crop(c['source_raster_box']);p=O/'positive_crops'/(g+'_first_ready.png');crop.save(p);positives.append(dict(key=first['key'],source=g,index=first['index'],source_path=source['JPEG']['path'],source_sha256=sha(source['JPEG']['path']),box=c['source_raster_box'],mask_path=c['mask_path'],mask_sha256=sha(c['mask_path']),crop_path=p.as_posix(),crop_sha256=sha(p),RGB_pixel_sha256=hashlib.sha256(np.asarray(crop).tobytes()).hexdigest(),target_codepoints=first['target_codepoints'],subset=first['subset'],original_feature_keys=first['feature_keys'],reference_kind='unchanged_documentary_training_target'))
assert len(manifest)==16 and len(positives)==4;sheet.save(O/'corner_review_sheet.png');dump(O/'crop_manifest.json',manifest);dump(O/'positive_control_manifest.json',positives);dump(O/'phase1_execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,candidate_logits_or_outputs_computed=False,reader_features_computed=False,annotations_complete=False,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(dict(crops=16,positive_controls=4,review_sheet=(O/'corner_review_sheet.png').as_posix(),no_candidate_reader_outputs=True))
