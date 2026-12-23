from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json,hashlib
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.mask_support import source_coverage,partition_support
from src.imaging.line_ctc_control import features,encode
from src.imaging.verified_checkpoint_io import verified_npz
from src.imaging.nonlinear_scores import score_example,aggregate
O=Path('results/E167/v1');r=load('data/metadata/E167_preregistration.json');assert not (O/'features.npz').exists() and not (O/'outputs.jsonl').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
model=np.load(r['model_path']);arms=r['arms'];params={a:{k:model[a+'_'+k] for k in ('W1','W2')} for a in arms};sources=load('results/E160/v1/acquired_sources.json');rows=[];arrays={};manifest=[];source_profiles=[];started=time.perf_counter();(O/'masks').mkdir()
for source in sources:
 source_id=source['source_id'];assert source_id in ('fit01','fit02','fit03','fit04') and source['role']=='FIT';P=Path('results/E160/v1')/source_id;contracts=load(P/'line_contract.json');old=np.load(P/'features.npz');stored={}
 with Image.open(source['JPEG']['path']) as image:
  shape=(image.height,image.width);box_masks=[]
  for c in contracts:
   if not c['geometry_ready']:continue
   with Image.open(c['mask_path']) as m:raw=np.array(m)
   assert raw.dtype==np.uint8 and set(np.unique(raw))<=set((0,255)) and sha(c['mask_path'])==c['mask_sha256'];mask=raw==255;stored[c['index']]=mask;box_masks.append((c['source_raster_box'],mask))
  coverage=source_coverage(box_masks,shape);source_profiles.append(dict(source=source_id,masks=len(box_masks),multiple_mask_pixels=int((coverage>1).sum()),maximum_coverage=int(coverage.max())))
  for c in contracts:
   if not c['evaluation_ready']:continue
   box=c['source_raster_box'];gray=np.array(image.crop(box).convert('L'));mask=stored[c['index']];unique,ambiguous=partition_support(mask,box,coverage)
   for kind,support in (('full',mask),('unique',unique),('ambiguous',ambiguous)):
    X,view=features(gray,support);key=f'{source_id}__{c["index"]:03d}__{kind}'
    if kind=='full':assert np.array_equal(X,old[c['feature_key']])
    mp=O/'masks'/f'{key}.png';Image.fromarray(support.astype(np.uint8)*255).save(mp);arrays[key]=X;index=f'{source_id}:{c["index"]:03d}:{kind}';row=dict(index=index,role=source_id+':'+kind,features=X,target_labels=encode(c['target_codepoints']));rows.append(row);manifest.append(dict(index=index,source=source_id,source_line_index=c['index'],support=kind,feature_key=key,T=len(X),source_box=box,gray_crop_sha256=hashlib.sha256(gray.tobytes()).hexdigest(),support_pixels=int(support.sum()),original_support_pixels=int(mask.sum()),empty_support=not support.any(),mask_path=mp.as_posix(),mask_sha256=sha(mp),feature_sha256=hashlib.sha256(X.tobytes()).hexdigest(),target_codepoints=c['target_codepoints'],original_E165_index=f'{source_id}:{c["index"]:03d}',source_role='FIT'))
assert len(rows)==len(manifest)==276;verified_npz(O/'features.npz',arrays);dump(O/'intervention_manifest.json',manifest);dump(O/'source_support_profiles.json',source_profiles);outputs=[];tasks=[(a,m,row) for a in arms for m in ('greedy','beam32') for row in rows];inference=time.perf_counter()
with (O/'outputs.jsonl').open('x',encoding='utf-8') as f:
 for a,m,row in tasks:
  out=dict(arm=a,**score_example(row,params[a],m));outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%46==0:dump(O/'progress.json',dict(completed=len(outputs),total=len(tasks),seconds=time.perf_counter()-inference));print(dict(outputs=len(outputs),total=len(tasks),seconds=time.perf_counter()-inference),flush=True)
  if time.perf_counter()-inference>=1500:break
roles=[g+':'+kind for g in ('fit01','fit02','fit03','fit04') for kind in ('full','unique','ambiguous')];metrics=[dict(arm=a,mode=m,role=g,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['role'])==(a,m,g)])) for a in arms for m in ('greedy','beam32') for g in roles];dump(O/'metrics.json',metrics);full=len(outputs)==len(tasks)==2208
macros=[dict(arm=a,mode=m,support=k,source_macro_CER=float(np.mean([next(z['CER'] for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g+':'+k)) for g in ('fit01','fit02','fit03','fit04')])) if full else None) for a in arms for m in ('greedy','beam32') for k in ('full','unique','ambiguous')];dump(O/'macro_metrics.json',macros)
def macro(a,k):return next(z['source_macro_CER'] for z in macros if (z['arm'],z['mode'],z['support'])==(a,'beam32',k))
def metric(a,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,'beam32',g))
primary=full and macro('paired_4','unique')<=macro('paired_4','full')+.10 and all(metric('paired_4',g+':unique')['CER']<metric('mispaired_4',g+':unique')['CER'] for g in ('fit01','fit02','fit03','fit04'));secondary=full and macro('paired_4','ambiguous')>=macro('paired_4','unique');assert sha(r['model_path'])==r['model_sha256'];summary=dict(full_completed=full,outputs=len(outputs),planned_outputs=len(tasks),ready_rows=92,interventions=276,primary_pass=primary,secondary_pass=secondary,source_glyph_truth_certified=False,source_labels_changed=False,model_updates=0,CAL_source_CONTENT_or_pixels_accessed=False,FINAL_unselected_author_test_native_exposed=False);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,inference_seconds=time.perf_counter()-inference,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
