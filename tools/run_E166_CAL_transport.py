from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json,numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.bounded_members import MemberAcquirer
from src.imaging.qualified_source import qualify
from src.imaging.line_ctc_control import encode
from src.imaging.nonlinear_scores import score_example,aggregate
O=Path('results/E166/v1');r=load('data/metadata/E166_preregistration.json');assert not (O/'acquisition.json').exists() and not (O/'final_outputs.jsonl').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
cohort=load('results/E159/v1/selected_cohort.json');selected=[z for z in cohort if z['role']=='CAL'];assert len(selected)==2 and all(not z['source_CONTENT_loaded'] and not z['selected_JPEG_loaded'] for z in selected)
exposure=dict(started_utc=datetime.now(timezone.utc).isoformat(),scope='E159CALonly fixed four E165round800 arms',frozen_cohort_sha256=sha('results/E159/v1/selected_cohort.json'),pre_acquisition_weight_sha256=sha(r['model_path']),sources=[],CAL_exposure_started=True,FINAL_unselected_author_test_native_exposed=False,source_labels_edited=False,policy_gates_upgraded=False,model_updates=0);ep=Path('data/metadata/E166_exposure.json');dump(ep,exposure);started=time.perf_counter();acquirer=MemberAcquirer('data/raw/E166_CAL_sources',O/'acquisition.json','https://zenodo.org/records/5167263/files/BiblIA_dataset.zip?download=1',546198414,max_requests=8,max_body_bytes=6000000);acquired=[];summaries=[];failure=None
try:
 for number,z in enumerate(selected,1):
  source_id=f'cal{number:02d}';src=z['source'];xml=acquirer.acquire(src['XML_entry'],source_id+'_xml');jpg=acquirer.acquire(src['JPEG_entry'],source_id+'_image');rec=dict(source_id=source_id,documentary_key=z['exact_documentary_key'],role='CAL',original_author_role='train',XML=xml,JPEG=jpg,XML_CONTENT_parse_attempted=False,JPEG_load_attempted=False,XML_CONTENT_parsed=False,JPEG_programmatically_loaded=False,pixels_visually_reviewed=False);acquired.append(rec);exposure['sources'].append(rec);dump(ep,exposure);dump(O/'acquired_sources.json',acquired);print(dict(acquired=source_id,seconds=time.perf_counter()-started),flush=True)
  if time.perf_counter()-started>300:raise ValueError('network cap after completed source')
 acquirer.finish('complete');qstart=time.perf_counter()
 for rec in acquired:
  rec.update(XML_CONTENT_parse_attempted=True,JPEG_load_attempted=True);dump(ep,exposure);dump(O/'acquired_sources.json',acquired);summary=qualify(rec['XML']['path'],rec['JPEG']['path'],O/rec['source_id'],rec['source_id'],Path(rec['JPEG']['entry']['path']).name);summaries.append(summary);rec.update(XML_CONTENT_parsed=True,JPEG_programmatically_loaded=True);dump(ep,exposure);dump(O/'acquired_sources.json',acquired);dump(O/'source_summaries.json',summaries);print(summary,flush=True)
  if time.perf_counter()-qstart>180:raise ValueError('qualification cap after completed source')
except Exception as e:
 failure=type(e).__name__+': '+str(e);acquirer.finish('failed_stop',failure);dump(O/'failure.json',dict(error=failure,created_utc=datetime.now(timezone.utc).isoformat(),no_retry_or_source_substitution=True));print(dict(failure=failure),flush=True)
full=failure is None and len(acquired)==len(summaries)==2;gate=full and all(s['frame_ready'] and s['ready_rows']>=5 for s in summaries);dump(O/'qualification_summary.json',dict(full_acquisition_and_qualification=full,qualification_gate_pass=gate,acquired_sources=len(acquired),qualified_sources=len(summaries),ready_rows_per_source={z['source_id']:z['ready_rows'] for z in summaries},ready_rows_total=sum(z['ready_rows'] for z in summaries),ready_reference_characters=sum(z['ready_reference_characters'] for z in summaries),failure=failure,source_truth_or_rights_certified=False))
rows=[];white=[];manifest=[];archive=np.load(r['model_path']);arms=r['model_arms'];params={a:{k:archive[a+'_'+k] for k in ('W1','W2')} for a in arms};assert sha(r['model_path'])==r['model_sha256'];inference=time.perf_counter()
if gate:
 for source in ('cal01','cal02'):
  P=O/source;F=np.load(P/'features.npz')
  for c in load(P/'line_contract.json'):
   if not c['evaluation_ready']:continue
   key=f'{source}:{c["index"]:03d}';X=F[c['feature_key']];rows.append(dict(index=key,role=source,features=X,target_labels=encode(c['target_codepoints'])));W=np.zeros_like(X);W[:,-1]=1;white.append(dict(index='matched_white:'+key,role='matched_white:'+source,features=W,target_labels=[]));manifest.append(dict(index=key,source=source,source_line_index=c['index'],feature_key=c['feature_key'],feature_source=(P/'features.npz').as_posix(),T=len(X),target_codepoints=c['target_codepoints'],role='CAL'))
dump(O/'evaluation_manifest.json',manifest);tasks=[(a,m,row) for a in arms for m in ('greedy','beam32') for row in rows+white];outputs=[]
with (O/'final_outputs.jsonl').open('x',encoding='utf-8') as f:
 for a,m,row in tasks:
  out=dict(arm=a,**score_example(row,params[a],m));outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%32==0:dump(O/'progress.json',dict(completed=len(outputs),total=len(tasks),seconds=time.perf_counter()-inference));print(dict(outputs=len(outputs),total=len(tasks),seconds=time.perf_counter()-inference),flush=True)
  if time.perf_counter()-inference>=900:break
roles=('cal01','cal02','matched_white:cal01','matched_white:cal02');metrics=[dict(arm=a,mode=m,role=g,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['role'])==(a,m,g)])) for a in arms for m in ('greedy','beam32') for g in roles];dump(O/'metrics.json',metrics);complete=gate and len(outputs)==len(tasks)
def metric(a,m,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g))
macros=[dict(arm=a,mode=m,source_macro_CER=float(np.mean([metric(a,m,g)['CER'] for g in ('cal01','cal02')])) if complete else None) for a in arms for m in ('greedy','beam32')];dump(O/'macro_metrics.json',macros)
def macro(a):return next(z['source_macro_CER'] for z in macros if z['arm']==a and z['mode']=='beam32')
reading=complete and all(metric('paired_4','beam32',g)['CER']<=.5 and metric('paired_4','beam32',g)['CER']<metric('mispaired_4','beam32',g)['CER'] for g in ('cal01','cal02'));null=complete and all(metric('paired_4',m,g)['nonempty_outputs']==0 for m in ('greedy','beam32') for g in ('matched_white:cal01','matched_white:cal02'));tradeoff=complete and macro('paired_4')<=macro('paired_1')+.05;assert sha(r['model_path'])==r['model_sha256'];summary=dict(full_evaluation_completed=complete,qualification_gate_pass=gate,ready_rows=len(rows),outputs=len(outputs),planned_outputs=len(tasks),reading_prediction_pass=reading,matched_white_prediction_pass=null,primary_transport_prediction_pass=reading and null,secondary_reading_cost_prediction_pass=tradeoff,model_updates=0,CAL_exposed=bool(acquirer.ledger['attempts']),FINAL_unselected_author_test_native_exposed=False,source_glyph_truth_certified=False);dump(O/'summary.json',summary);dump(O/'post_evaluation_model_check.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),model_sha256=sha(r['model_path']),unchanged=True));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,inference_seconds=time.perf_counter()-inference,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())+sum(p.stat().st_size for p in Path('data/raw/E166_CAL_sources').rglob('*') if p.is_file())));print(summary,flush=True)
