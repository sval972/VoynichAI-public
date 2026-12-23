"""Apply the unchanged FIT-defined literal policy to exposed CAL; never rescue a failed gate."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,time,hashlib
from collections import Counter
from xml.dom import minidom
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.punctuation_export import qualify_metadata,ALPHABET32
from src.imaging.line_ctc_control import features
from src.imaging.finer_bands import finer_features
from src.imaging.export_ctc32 import encode32,score32
from src.imaging.nonlinear_scores import aggregate
from src.imaging.native_checkpoint_io import native_verified_npz

O=Path('results/E174/v1');r=load('data/metadata/E174_preregistration.json');assert not (O/'qualification_summary.json').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
started=time.perf_counter();sources=load('results/E166/v1/acquired_sources.json');assert len(sources)==2 and all(s['role']=='CAL' for s in sources);summaries=[];qualified={};reasons=[];oldretained=[]
exposure=dict(started_utc=datetime.now(timezone.utc).isoformat(),scope='unchanged FIT-defined literal32 policy, all four frozen E172 arms',CAL_previously_exposed_for_qualification=True,CAL_text_reparsed=True,CAL_JPEG_loaded_for_inference=False,CAL_used_for_fitting=False,source_labels_changed=False,FINAL_unselected_author_test_native_exposed=False,model_updates=0,thresholds_selected=0);dump(Path('data/metadata/E174_exposure.json'),exposure)
for source in sources:
 g=source['source_id'];assert load(f'results/E166/v1/{g}/summary.json')['frame_ready'];raw=Path(source['XML']['path']).read_bytes();nodes=minidom.parseString(raw).getElementsByTagNameNS('*','TextLine');contracts=load(f'results/E166/v1/{g}/line_contract.json');assert len(nodes)==len(contracts);records=[]
 for node,c in zip(nodes,contracts):
  strings=[z.getAttribute('CONTENT') for z in node.getElementsByTagNameNS('*','String')];assert strings==[z['content'] for z in c['source_strings']]
  q=qualify_metadata(c['source_strings'],c['geometry_ready'],c['source_raster_box']);record=dict(source=g,index=c['index'],line_id=c['line_id'],original_evaluation_ready=c['evaluation_ready'],qualification=q);records.append(record)
  if c['evaluation_ready']:assert q['evaluation_ready'] and q['eligibility']['codepoints']==c['target_codepoints'];oldretained.append(f'{g}:{c["index"]:03d}')
 qualified[g]=records;dump(O/(g+'_qualification.json'),records);count=Counter(reason for z in records for reason in z['qualification']['reasons']);reasons.append(dict(source=g,reasons=dict(count)));summaries.append(dict(source=g,lines=len(records),original_ready=sum(c['evaluation_ready'] for c in contracts),literal32_eligible=sum(z['qualification']['eligibility']['eligible'] for z in records),ready_rows=sum(z['qualification']['evaluation_ready'] for z in records),ready_reference_characters=sum(len(z['qualification']['eligibility']['codepoints']) for z in records if z['qualification']['evaluation_ready']),geometry_frame_inherited_from_E166=True))
assert len(oldretained)==25 and sum(z['lines'] for z in summaries)==85;gate=all(z['ready_rows']>=5 for z in summaries);N=sum(z['ready_rows'] for z in summaries);dump(O/'source_summaries.json',summaries);dump(O/'reason_counts.json',reasons);dump(O/'retained_original25.json',oldretained);dump(O/'qualification_summary.json',dict(complete=True,qualification_gate_pass=gate,ready_rows=N,ready_rows_per_source={z['source']:z['ready_rows'] for z in summaries},minimum_per_source=5,source_labels_changed=False));freeze=load('results/E172/v1/final_model_freeze.json');assert sha(freeze['model_path'])==r['endpoint_sha256'];dump(O/'pre_evaluation_model_freeze.json',dict(model_path=freeze['model_path'],sha256=sha(freeze['model_path']),completed_rounds=600));saved=np.load(freeze['model_path']);arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');P={a:{k:saved[a+'_'+k] for k in ('W1','W2')} for a in arms};rows=[];whites=[];manifest=[];archives={}
if gate:
 exposure['CAL_JPEG_loaded_for_inference']=True;dump(Path('data/metadata/E174_exposure.json'),exposure)
 for source in sources:
  g=source['source_id'];contracts=load(f'results/E166/v1/{g}/line_contract.json');originalfeatures=np.load(f'results/E166/v1/{g}/features.npz')
  with Image.open(source['JPEG']['path']) as image:
   for c,z in zip(contracts,qualified[g]):
    q=z['qualification']
    if not q['evaluation_ready']:continue
    key=f'{g}:{c["index"]:03d}';gray=np.asarray(image.crop(c['source_raster_box']).convert('L'));mask=np.asarray(Image.open(c['mask_path']))==255;coarse,view=features(gray,mask);fine,fview=finer_features(gray,mask);assert np.array_equal(view,fview)
    if c['evaluation_ready']:assert np.array_equal(coarse,originalfeatures[c['feature_key']])
    X={'coarse':coarse,'fine':fine};fkeys={kind:f'{g}__{c["index"]:03d}__{kind}' for kind in X}
    for kind in X:archives[fkeys[kind]]=X[kind]
    target=q['eligibility']['codepoints'];subset='original25' if c['evaluation_ready'] else 'added';rows.append(dict(index=key,role=g,subset=subset,X=X,target_labels=encode32(target)));W={kind:np.zeros_like(matrix) for kind,matrix in X.items()}
    for kind in W:W[kind][:,-1]=1
    whites.append(dict(index='matched_white:'+key,role='matched_white:'+g,subset='white',X=W,target_labels=[]));manifest.append(dict(index=key,source=g,source_line_index=c['index'],T=len(coarse),subset=subset,target_codepoints=target,feature_keys=fkeys,source_box=c['source_raster_box'],mask_path=c['mask_path'],source_view_sha256=hashlib.sha256(view.tobytes()).hexdigest()))
 assert len(rows)==N;native_verified_npz(O/'features.npz',archives)
dump(O/'evaluation_manifest.json',manifest);tasks=[(a,m,row) for a in arms for m in ('greedy','beam32') for row in rows+whites];outputs=[];evalstart=time.perf_counter()
with (O/'outputs.jsonl').open('x',encoding='utf-8') as file:
 for a,m,row in tasks:
  out=dict(arm=a,subset=row['subset'],**score32(dict(index=row['index'],role=row['role'],features=row['X'][a.rsplit('_',1)[1]],target_labels=row['target_labels']),P[a],m));outputs.append(out);file.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');file.flush()
  if len(outputs)%40==0:dump(O/'progress.json',dict(outputs=len(outputs),total=len(tasks),seconds=time.perf_counter()-evalstart));print(dict(outputs=len(outputs),total=len(tasks)),flush=True)
  if time.perf_counter()-evalstart>=1800:break
roles=('cal01','cal02','matched_white:cal01','matched_white:cal02');M=[dict(arm=a,mode=m,role=g,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['role'])==(a,m,g)])) for a in arms for m in ('greedy','beam32') for g in roles];dump(O/'metrics.json',M);subset=[dict(arm=a,mode=m,role=g,subset=sub,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['role'],z['subset'])==(a,m,g,sub)])) for a in arms for m in ('greedy','beam32') for g in ('cal01','cal02') for sub in ('original25','added')];dump(O/'subset_metrics.json',subset)
def metric(a,m,g):return next(z for z in M if (z['arm'],z['mode'],z['role'])==(a,m,g))
full=gate and len(outputs)==16*N;macro=[dict(arm=a,mode=m,source_macro_CER=float(np.mean([metric(a,m,g)['CER'] for g in ('cal01','cal02')])) if full else None) for a in arms for m in ('greedy','beam32')];dump(O/'macro_metrics.json',macro);transport=full and all(metric('paired_'+kind,'beam32',g)['CER']<metric('mispaired_'+kind,'beam32',g)['CER'] for kind in ('coarse','fine') for g in ('cal01','cal02'));fit=full and all(metric('paired_'+kind,'beam32',g)['CER']<=.5 for kind in ('coarse','fine') for g in ('cal01','cal02'));null=full and all(metric('paired_'+kind,m,'matched_white:'+g)['nonempty_outputs']==0 for kind in ('coarse','fine') for m in ('greedy','beam32') for g in ('cal01','cal02'));dump(O/'post_evaluation_model_check.json',dict(endpoint_sha256=sha(freeze['model_path']),unchanged=sha(freeze['model_path'])==r['endpoint_sha256'],model_updates=0));dump(O/'summary.json',dict(qualification_complete=True,qualification_gate_pass=gate,full_inference_completed=full,rows=85,ready_rows=N,conditional_outputs_expected=16*N,outputs=len(outputs),transport_prediction_pass=transport,source_fit_prediction_pass=fit,matched_white_refusal_prediction_pass=null,primary_engineering_prediction_pass=full and transport and fit and null,accuracy_evaluated=full,model_updates=0,thresholds_selected=0,source_labels_changed=False,CAL_used_for_fitting=False,FINAL_unselected_author_test_native_exposed=False));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,evaluation_seconds=time.perf_counter()-evalstart,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(load(O/'summary.json'),flush=True)
