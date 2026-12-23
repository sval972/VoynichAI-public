from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.bounded_members import MemberAcquirer
from src.imaging.qualified_source import qualify
O=Path('results/E160/v1');r=load('data/metadata/E160_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
cohort=load('results/E159/v1/selected_cohort.json');fit=[z for z in cohort if z['role']=='FIT'];assert len(fit)==4 and all(not z['source_CONTENT_loaded'] and not z['selected_JPEG_loaded'] for z in fit);exposure=dict(started_utc=datetime.now(timezone.utc).isoformat(),scope='E159FITonly',frozen_cohort_sha256=sha('results/E159/v1/selected_cohort.json'),sources=[],CAL_FINAL_author_test_native_exposed=False,source_labels_edited=False,policy_gates_upgraded=False);ep=Path('data/metadata/E160_exposure.json');dump(ep,exposure);start=time.perf_counter();acquirer=MemberAcquirer('data/raw/E160_sources',O/'acquisition.json','https://zenodo.org/records/5167263/files/BiblIA_dataset.zip?download=1',546198414);acquired=[];summaries=[];failure=None
try:
 for number,z in enumerate(fit,1):
  source_id=f'fit{number:02d}';src=z['source'];xml=acquirer.acquire(src['XML_entry'],source_id+'_xml');jpg=acquirer.acquire(src['JPEG_entry'],source_id+'_image');rec=dict(source_id=source_id,documentary_key=z['exact_documentary_key'],role='FIT',XML=xml,JPEG=jpg,XML_CONTENT_parsed=False,JPEG_programmatically_loaded=False,pixels_visually_reviewed=False);acquired.append(rec);exposure['sources'].append(rec);dump(ep,exposure);dump(O/'acquired_sources.json',acquired);print(dict(acquired=source_id,bytes=xml['bytes']+jpg['bytes'],seconds=round(time.perf_counter()-start,2)),flush=True)
  if time.perf_counter()-start>600:raise ValueError('network phase cap reached after completed source')
 acquirer.finish('complete');qstart=time.perf_counter()
 for rec in acquired:
  summary=qualify(rec['XML']['path'],rec['JPEG']['path'],O/rec['source_id'],rec['source_id'],Path(rec['JPEG']['entry']['path']).name);summaries.append(summary);rec.update(XML_CONTENT_parsed=True,JPEG_programmatically_loaded=True);dump(ep,exposure);dump(O/'acquired_sources.json',acquired);dump(O/'source_summaries.json',summaries);print(summary,flush=True)
  if time.perf_counter()-qstart>300:raise ValueError('qualification phase cap reached after completed source')
except Exception as e:failure=type(e).__name__+': '+str(e);acquirer.finish('failed_stop',failure);dump(O/'failure.json',dict(error=failure,created_utc=datetime.now(timezone.utc).isoformat(),no_retry_or_source_substitution=True));print(dict(failure=failure),flush=True)
full=failure is None and len(acquired)==len(summaries)==4;summary=dict(full_acquisition_and_qualification=full,acquired_sources=len(acquired),qualified_sources=len(summaries),ready_rows_per_source={z['source_id']:z['ready_rows'] for z in summaries},ready_rows_total=sum(z['ready_rows'] for z in summaries),ready_reference_characters=sum(z['ready_reference_characters'] for z in summaries),primary_data_gate_pass=full and all(z['frame_ready'] and z['ready_rows']>=10 for z in summaries),failure=failure,new_native_data=False,CAL_FINAL_author_test_exposed=False,model_fitted=False,source_truth_or_rights_certified=False);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start,CPU_only=True,total_new_artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())+sum(p.stat().st_size for p in Path('data/raw/E160_sources').rglob('*') if p.is_file())));print(summary,flush=True)
