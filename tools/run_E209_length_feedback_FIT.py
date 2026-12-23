"""E209 same-parameter horizontal-context four-arm FIT learning; unchanged documentary labels and width coverage."""
from pathlib import Path
import sys,time,json,gzip,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from tools.run_positional_inventory import load,dump,sha
from tools.E209_length_FIT_helpers import ARMS,WEIGHTS,historical_rows,tensor_inputs,models,background_rows,key_array
from tools.E190_pixel_geometry_helpers import checkpoint_arrays
from src.imaging.local_pixel_reader import optimizer
from src.imaging.expected_length_update import update_length
from src.imaging.pixel_fit_geometry import width_schedule,prepare_reading
from src.imaging.native_checkpoint_io import native_verified_npz
from src.imaging.balanced_fit import BalancedCycles,empty_recipe,empty_raster
from src.imaging.ctc_numpy import greedy_decode,edit_distance,loss_gradient
from src.imaging.export_ctc32 import decode32
from src.imaging.export_prefix_beam32 import prefix_beam_export32
from tools.source2_verification_helpers import metric
O=Path('results/E209/v1');r=load('data/metadata/E209_preregistration.json');assert not (O/'training_manifest.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'] and torch.__version__=='2.6.0+cu124';configure(torch);rows,metadata,groups,donors=historical_rows();arrays={};old=np.load('results/E172/v1/features.npz',allow_pickle=False)
for k,z in rows.items():
 np.testing.assert_array_equal(z['views']['original']['X'],old[next(x for x in metadata if x['key']==k)['feature_keys']['coarse']])
 for geometry,view in z['views'].items():
  for field,a in view.items():arrays[key_array(k,geometry,field)]=a
old.close();native_verified_npz(O/'source_views.npz',arrays);dump(O/'training_manifest.json',metadata);inputs={(kind,k,geometry):tensor_inputs(kind,view) for kind in ('zero','length') for k,z in rows.items() for geometry,view in z['views'].items()};M=models();A={a:optimizer(m.parameters()) for a,m in M.items()};sampler=BalancedCycles(groups,seed=191003);counts={k:0 for k in rows};orders=[];start=time.perf_counter();n=0;occurrence=0;native_verified_npz(O/'checkpoints/round_000.npz',checkpoint_arrays(M,A))
with (O/'updates.jsonl.gz').open('xb') as ur,(O/'empty_training_ledger.jsonl.gz').open('xb') as lr,gzip.GzipFile(fileobj=ur,mode='wb',mtime=0) as uf,gzip.GzipFile(fileobj=lr,mode='wb',mtime=0) as lf:
 for n in range(1,601):
  geometry=width_schedule(n);keys=[k for _,k in sampler.next()];orders.append(dict(round=n,geometry=geometry,keys=keys));losses={a:0. for a in ARMS}
  for key in keys:
   row=rows[key];counts[key]+=1;T=len(row['views'][geometry]['X']);recipe=empty_recipe(occurrence,T);gray=empty_raster(recipe);reading,X=prepare_reading(gray,np.ones_like(gray,bool));empty={kind:tensor_inputs(kind,dict(reading=reading,X=X)) for kind in ('zero','length')};lf.write((json.dumps(dict(occurrence=occurrence,key=key,geometry=geometry,recipe=recipe,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest()),separators=(',',':'))+'\n').encode());occurrence+=1
   for case in ('real','empty'):
    for arm,kind in ARMS.items():
     target=(row['target_labels'] if arm.startswith('paired') else rows[donors[key]]['target_labels']) if case=='real' else [];tensor=inputs[kind,key,geometry] if case=='real' else empty[kind];value,norm=update_length(M[arm],A[arm],tensor,target,WEIGHTS[kind]);losses[arm]+=value;step=int(next(iter(A[arm].state.values()))['step']);uf.write((json.dumps(dict(round=n,key=key,geometry=geometry,case=case,arm=arm,step=step,loss=value,unclipped_gradient_norm=norm),separators=(',',':'))+'\n').encode())
  if n%20==0:
   uf.flush();lf.flush();native_verified_npz(O/f'checkpoints/round_{n:03d}.npz',checkpoint_arrays(M,A));dump(O/'progress.json',dict(round=n,updates_per_arm=n*64,mean_training_loss={a:v/64 for a,v in losses.items()},seconds=time.perf_counter()-start));dump(O/'train_orders.json',orders);dump(O/'sample_counts.json',counts);print(load(O/'progress.json'),flush=True)
  if time.perf_counter()-start>=3600 and n<600:
   if n%20:native_verified_npz(O/f'checkpoints/round_{n:03d}.npz',checkpoint_arrays(M,A))
   break
dump(O/'train_orders.json',orders);dump(O/'sample_counts.json',counts)
if n<600:dump(O/'incomplete.json',dict(stage='training',rounds=n,updates_per_arm=n*64,reason='fixed3600secondcap',endpoint_not_evaluated=True));sys.exit(2)
dump(O/'final_model_freeze.json',dict(rounds=600,model_path=(O/'checkpoints/round_600.npz').as_posix(),model_sha256=sha(O/'checkpoints/round_600.npz'),fresh_seed=191003,all_updates_finished=True,CAL_FINAL_native_exposed=False));nulls=background_rows();allrows=[dict(key=k,role=z['source'],subset=z['subset'],target_labels=z['target_labels'],views={'original':z['views']['original']}) for k,z in rows.items()]+nulls;emissions={}
with torch.no_grad():
 for arm,kind in ARMS.items():
  for z in allrows:emissions[arm+'__'+z['key'].replace(':','__')]=M[arm](tensor_inputs(kind,z['views']['original'])).detach().cpu().double().numpy()
native_verified_npz(O/'endpoint_emissions.npz',emissions);outputs=[];evalstart=time.perf_counter();total=2048
with (O/'endpoint_outputs.jsonl').open('x',encoding='utf-8') as f:
 for arm in ARMS:
  for mode in ('greedy','beam32'):
   for z in allrows:
    a=emissions[arm+'__'+z['key'].replace(':','__')];target=z['target_labels'];beam=None if mode=='greedy' else prefix_beam_export32(a,32);pred=greedy_decode(a) if beam is None else beam['labels'];out=dict(arm=arm,mode=mode,index=z['key'],role=z['role'],subset=z['subset'],target_codepoints=decode32(target),predicted_codepoints=decode32(pred),target_labels=target,predicted_labels=pred,target_length=len(target),decoded_length=len(pred),edit_errors=edit_distance(target,pred),reference_CTC_loss=loss_gradient(a,target)[0],exact_selected_log_probability=-loss_gradient(a,pred)[0],beam=beam);outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
    if len(outputs)%128==0:dump(O/'inference_progress.json',dict(outputs=len(outputs),total=total,seconds=time.perf_counter()-evalstart));print(load(O/'inference_progress.json'),flush=True)
    if time.perf_counter()-evalstart>=3600 and len(outputs)<total:dump(O/'incomplete.json',dict(stage='inference',outputs=len(outputs),total=total,reason='fixed3600secondcap',predicates_not_scored=True));sys.exit(2)
roles=list(groups)+['reused_letter_free_background','prospective_Gaussian_background'];metrics=[dict(arm=a,mode=m,role=g,**metric([z for z in outputs if (z['arm'],z['mode'],z['role'])==(a,m,g)])) for a in ARMS for m in ('greedy','beam32') for g in roles];subs=[dict(arm=a,mode=m,role=g,subset=s,**metric([z for z in outputs if (z['arm'],z['mode'],z['role'],z['subset'])==(a,m,g,s)])) for a in ARMS for m in ('greedy','beam32') for g in groups for s in ('original92','added')]
def get(a,m,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g))
macro=[dict(arm=a,mode=m,source_macro_CER=float(np.mean([get(a,m,g)['CER'] for g in groups]))) for a in ARMS for m in ('greedy','beam32')];backgrounds=roles[-2:];totals=[dict(arm=a,mode=m,nonempty_outputs=sum(get(a,m,g)['nonempty_outputs'] for g in backgrounds),decoded_codepoints=sum(get(a,m,g)['decoded_codepoints'] for g in backgrounds)) for a in ARMS for m in ('greedy','beam32')];correspondence=all(get('paired_'+kind,'beam32',g)['CER']<get('mispaired_'+kind,'beam32',g)['CER'] for kind in ('zero','length') for g in groups);fit=all(get('paired_length','beam32',g)['CER']<=.5 for g in groups);refusal=all(get('paired_length',m,g)['nonempty_outputs']==0 for m in ('greedy','beam32') for g in backgrounds);improvement=all(get('paired_length','beam32',g)['CER']<get('paired_zero','beam32',g)['CER'] for g in groups)
for name,value in [('metrics',metrics),('subset_metrics',subs),('macro_metrics',macro),('background_totals',totals)]:dump(O/(name+'.json'),value)
dump(O/'summary.json',dict(full_budget_completed=True,completed_rounds=600,updates_per_arm=38400,total_updates=153600,outputs=2048,emission_matrices=1024,primary_correspondence_pass=correspondence,source_fit_pass=fit,generated_background_refusal_pass=refusal,primary_count_feedback_improvement_pass=improvement,joint_engineering_pass=correspondence and fit and refusal and improvement,parameter_count_per_arm=7696,initial_seed=191003,fixed_span=15,zero_weight=0.,length_weight=.25,rows=176,original92retained=True,added84retained=True,source_labels_changed=False,canonical_C_tensor_layout=True,width_augmentation_applied=True,balanced_sample_counts={g:sum(counts[k] for k in keys) for g,keys in groups.items()},adaptive_FIT_only=True,CAL_FINAL_native_unselected_author_test_exposed=False,physical_glyph_truth_certified=False));dump(O/'execution.json',dict(seconds=time.perf_counter()-start,training_seconds=evalstart-start,inference_seconds=time.perf_counter()-evalstart,CUDA_peak_allocated_bytes=torch.cuda.max_memory_allocated(),artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(load(O/'summary.json'),flush=True)
