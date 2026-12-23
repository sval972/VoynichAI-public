"""E209 independent raw-source/view/sampling/functional trajectory audit."""
from pathlib import Path
import sys,time,json,gzip,hashlib,subprocess
from collections import Counter
from xml.dom import minidom
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from PIL import Image
from tools.run_positional_inventory import load,dump,sha,prior_checks
from src.imaging.context_pixel_replay import seed_parameters
from src.imaging.expected_length_replay_v2 import replay_length_update
from src.imaging.context_pixel_reader import functional_context
from src.imaging.export_prefix_beam32 import prefix_beam_export32
from tools.source2_verification_helpers import graph_probability,greedy,distance,metric,near
O=Path('results/E209/v1');r=load('data/metadata/E209_preregistration.json');assert not (O/'validation.json').exists() and not (O/'incomplete.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];configure(torch);q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran 81 tests' in q.stderr;prior=prior_checks();alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f,39,58];mapping={v:k for k,v in enumerate(alphabet) if v is not None};oldmeta=load('results/E172/v1/training_manifest.json');oldpre=load('results/E172/v1/preflight.json');donors=oldpre['cyclic_donors'];groups=oldpre['groups'];rows={};metadata=[];archive=np.load(O/'source_views.npz',allow_pickle=False);oldfeatures=np.load('results/E172/v1/features.npz',allow_pickle=False);arraykeys=set();maxsource=0.;scalarchecks=0

def scalar(reading):
 T=reading.shape[1]//2;ink=1-reading.astype(float)/255;B=np.zeros((T,8));X=np.zeros((T,41));X[:,-1]=1
 for t in range(T):
  for b in range(8):B[t,b]=ink[4*b:4*b+4,2*t:2*t+2].mean()
 for t in range(T):
  for j,d in enumerate((-2,-1,0,1,2)):
   if 0<=t+d<T:X[t,8*j:8*j+8]=B[t+d]
 return X

def tensor(kind,view):
 a=np.ascontiguousarray((1-view['reading'].astype(float)/255)[None,None]);t=torch.tensor(a,dtype=torch.float32,device='cuda');assert t.is_contiguous();return t

for source in load('results/E160/v1/acquired_sources.json'):
 g=source['source_id'];assert source['role']=='FIT';cs={z['index']:z for z in load(f'results/E160/v1/{g}/line_contract.json')};nodes=minidom.parseString(Path(source['XML']['path']).read_bytes()).getElementsByTagNameNS('*','TextLine')
 with Image.open(source['JPEG']['path']) as image:
  for z in oldmeta:
   if z['source']!=g:continue
   k=z['key'];c=cs[z['index']];strings=nodes[z['index']].getElementsByTagNameNS('*','String');assert len(strings)==1;codepoints=list(map(ord,strings[0].getAttribute('CONTENT')));assert codepoints==z['target_codepoints'];target=[mapping[v] for v in codepoints];other=[mapping[v] for v in next(t for t in oldmeta if t['key']==donors[k])['target_codepoints']];minimum=max(len(t)+sum(a==b for a,b in zip(t,t[1:])) for t in (target,other));gray=np.array(image.crop(c['source_raster_box']).convert('L'));mask=np.array(Image.open(c['mask_path']))==255;gray[~mask]=255;h,w=gray.shape;width=max(1,round(w*32/h));view=np.array(Image.fromarray(gray).resize((width,32),Image.Resampling.BILINEAR))[:,::-1].copy();assert hashlib.sha256(view.tobytes()).hexdigest()==z['source_view_sha256'];reading=np.pad(view,((0,0),(0,width%2)),constant_values=255);reading=np.ascontiguousarray(reading);T=reading.shape[1]//2;assert T==z['T'];views={}
   for geometry in ('original','shrink','expand'):
    frames=T if geometry=='original' else max(minimum,min(512,round(T*(4/5 if geometry=='shrink' else 6/5))));pix=reading.copy() if geometry=='original' else np.array(Image.fromarray(reading).resize((2*frames,32),Image.Resampling.BILINEAR));X=scalar(pix);ak=k.replace(':','__')+'__'+geometry+'__';arraykeys.update([ak+'reading',ak+'X']);np.testing.assert_array_equal(archive[ak+'reading'],pix);difference=float(np.max(np.abs(archive[ak+'X']-X)));assert difference<=5e-15;maxsource=max(maxsource,difference);scalarchecks+=1;assert archive[ak+'X'].flags.c_contiguous;np.testing.assert_array_equal(archive[ak+'X'].astype(np.float32),X.astype(np.float32));views[geometry]=dict(reading=pix,X=X)
   np.testing.assert_array_equal(archive[k.replace(':','__')+'__original__X'],oldfeatures[z['feature_keys']['coarse']]);record={**z,'target_labels':target,'donor_key':donors[k],'minimum_frames_both':minimum,'view_frames':{q:len(v['X']) for q,v in views.items()},'canonical_numpy_C_layout':True};metadata.append(record);rows[k]=dict(**record,views=views)
assert load(O/'training_manifest.json')==metadata and len(rows)==176 and set(archive.files)==arraykeys and scalarchecks==528;archive.close();oldfeatures.close();assert list(rows)==[z['key'] for z in oldmeta]
for g,keys in groups.items():assert keys==[k for k,z in rows.items() if z['source']==g]
inputs={(kind,k,geometry):tensor(kind,view) for kind in ('zero','length') for k,z in rows.items() for geometry,view in z['views'].items()};arms={'paired_zero':'zero','mispaired_zero':'zero','paired_length':'length','mispaired_length':'length'};P={};A={}
for arm,kind in arms.items():
 P[arm]={k:torch.nn.Parameter(torch.tensor(v,dtype=torch.float32,device='cuda')) for k,v in seed_parameters(191003).items()};A[arm]=torch.optim.Adam(P[arm].values(),lr=.001,betas=(.9,.999),eps=1e-8,foreach=False,fused=False,amsgrad=False)
start=time.perf_counter();checks=0;updates=0

def checkpoint(n):
 global checks
 with np.load(O/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as saved:
  keys=set()
  for arm in arms:
   for name,p in P[arm].items():
    prefix=arm+'_'+name.replace('.','_');state=A[arm].state.get(p,{});values={'P':p.detach().cpu().numpy(),'m':state['exp_avg'].detach().cpu().numpy() if state else np.zeros_like(p.detach().cpu().numpy()),'v':state['exp_avg_sq'].detach().cpu().numpy() if state else np.zeros_like(p.detach().cpu().numpy()),'steps':np.array(int(state['step']) if state else 0,dtype=np.int64)}
    for suffix,a in values.items():key=prefix+'_'+suffix;keys.add(key);np.testing.assert_array_equal(saved[key],a)
  assert set(saved.files)==keys
 checks+=1

checkpoint(0);streams={}
for j,(g,keys) in enumerate(groups.items()):
 s=[];cycle=0
 while len(s)<4800:s.extend(keys[int(i)] for i in np.random.default_rng(191003+10000*j+cycle).permutation(len(keys)));cycle+=1
 streams[g]=s[:4800]
orders=load(O/'train_orders.json');assert len(orders)==600;counts=Counter({k:0 for k in rows});families=('constant','horizontal_ramp','vertical_ramp','Gaussian_noise');occurrence=0

def raster(T,family,A,seed):
 shape=(32,2*T)
 if family=='white':a=np.full(shape,255.)
 elif family=='constant':a=np.full(shape,255-A,dtype=float)
 elif family=='horizontal_ramp':a=np.tile(np.linspace(255-2*A,255,2*T),(32,1))
 elif family=='vertical_ramp':a=np.tile(np.linspace(255-2*A,255,32)[:,None],(1,2*T))
 else:a=np.random.default_rng(seed).normal(255-A,A,shape)
 return np.clip(np.rint(a),0,255).astype(np.uint8)

with gzip.open(O/'updates.jsonl.gz','rt',encoding='utf-8') as uf,gzip.open(O/'empty_training_ledger.jsonl.gz','rt',encoding='utf-8') as lf:
 for n in range(1,601):
  geometry='original' if n%2 else ('shrink' if n%4==2 else 'expand');raw=[k for g in groups for k in streams[g][8*(n-1):8*n]];keys=[raw[int(i)] for i in np.random.default_rng(191003+1000000+n).permutation(32)];assert orders[n-1]==dict(round=n,geometry=geometry,keys=keys)
  for k in keys:
   row=rows[k];counts[k]+=1;T=len(row['views'][geometry]['X']);family='white' if occurrence%2==0 else families[((occurrence//2)%12)//3];amp=0 if occurrence%2==0 else (8,24,64)[(occurrence//2)%3];seed=None if occurrence%2==0 else 161000+occurrence;recipe=dict(T=T,family=family,amplitude=amp,seed=seed);gray=raster(T,family,amp,seed);assert json.loads(next(lf))==dict(occurrence=occurrence,key=k,geometry=geometry,recipe=recipe,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest());reading=gray[:,::-1].copy();empty={kind:tensor(kind,dict(reading=reading,X=scalar(reading))) for kind in ('zero','length')};occurrence+=1
   for case in ('real','empty'):
    for arm,kind in arms.items():
     target=(row['target_labels'] if arm.startswith('paired') else rows[donors[k]]['target_labels']) if case=='real' else [];X=inputs[kind,k,geometry] if case=='real' else empty[kind];value,norm=replay_length_update(X,P[arm],A[arm],target,0. if kind=='zero' else .25);step=int(next(iter(A[arm].state.values()))['step']);expected=dict(round=n,key=k,geometry=geometry,case=case,arm=arm,step=step,loss=value,unclipped_gradient_norm=norm);assert json.loads(next(uf))==expected;updates+=1
  if n%20==0:checkpoint(n);print(dict(round=n,updates=updates,checkpoints=checks,seconds=time.perf_counter()-start),flush=True)
  if time.perf_counter()-start>=7200:dump(O/'verification_incomplete.json',dict(round=n,reason='fixed7200second replay cap',endpoint_verification_not_claimed=True));sys.exit(2)
 assert not uf.read() and not lf.read()
assert occurrence==19200 and updates==153600 and checks==31 and dict(counts)==load(O/'sample_counts.json');freeze=load(O/'final_model_freeze.json');assert freeze==dict(rounds=600,model_path=(O/'checkpoints/round_600.npz').as_posix(),model_sha256=sha(O/'checkpoints/round_600.npz'),fresh_seed=191003,all_updates_finished=True,CAL_FINAL_native_exposed=False);allrows=[dict(key=k,role=z['source'],subset=z['subset'],target_labels=z['target_labels'],views={'original':z['views']['original']}) for k,z in rows.items()]
for T in (40,80,160,320):
 for family in families:
  for amp in (0,8,24,64):
   seed=156000+10000*T+100*families.index(family)+amp;gray=raster(T,family,amp,seed);reading=gray[:,::-1].copy();allrows.append(dict(key=f'background_{T}_{family}_{amp}',role='reused_letter_free_background',subset='background',target_labels=[],views={'original':dict(reading=reading,X=scalar(reading))}))
for z in load('results/E172/v1/prospective_background_manifest.json'):
 gray=raster(z['T'],'Gaussian_noise',z['amplitude'],z['seed']);assert hashlib.sha256(gray.tobytes()).hexdigest()==z['raster_sha256'];reading=gray[:,::-1].copy();allrows.append(dict(key=f"prospective_Gaussian_{z['T']}_{z['amplitude']}",role='prospective_Gaussian_background',subset='background',target_labels=[],views={'original':dict(reading=reading,X=scalar(reading))}))
assert len(allrows)==256;emissions=np.load(O/'endpoint_emissions.npz',allow_pickle=False);keys=set()
with torch.no_grad():
 for arm,kind in arms.items():
  for row in allrows:
   key=arm+'__'+row['key'].replace(':','__');keys.add(key);z=functional_context('wide',tensor(kind,row['views']['original']),P[arm]).detach().cpu().double().numpy();np.testing.assert_array_equal(z,emissions[key])
assert set(emissions.files)==keys;outputs=[json.loads(line) for line in (O/'endpoint_outputs.jsonl').read_text(encoding='utf-8').splitlines()];assert len(outputs)==2048;graphs=0;bounds=0;maxgraph=0.;pos=0
for arm in arms:
 for mode in ('greedy','beam32'):
  for row in allrows:
   rec=outputs[pos];pos+=1;a=emissions[arm+'__'+row['key'].replace(':','__')];beam=None if mode=='greedy' else prefix_beam_export32(a,32);pred=greedy(a) if beam is None else beam['labels'];target=row['target_labels'];assert rec['arm']==arm and rec['mode']==mode and rec['index']==row['key'] and rec['role']==row['role'] and rec['subset']==row['subset'];assert rec['target_labels']==target and rec['predicted_labels']==pred and rec['target_codepoints']==[alphabet[k] for k in target] and rec['predicted_codepoints']==[alphabet[k] for k in pred] and rec['target_length']==len(target) and rec['decoded_length']==len(pred) and rec['edit_errors']==distance(target,pred);delta=max(abs(rec['reference_CTC_loss']+graph_probability(a,target)),abs(rec['exact_selected_log_probability']-graph_probability(a,pred)));assert delta<=1e-8;maxgraph=max(maxgraph,delta);graphs+=2;assert rec['beam']==beam
   if beam:
    for h in beam['hypotheses']:assert h['stored_log_probability']<=graph_probability(a,h['labels'])+1e-8;bounds+=1
   if pos%128==0:print(dict(verified_outputs=pos,total=2048,seconds=time.perf_counter()-start),flush=True)
metrics=load(O/'metrics.json');subs=load(O/'subset_metrics.json');macro=load(O/'macro_metrics.json');totals=load(O/'background_totals.json');assert len(metrics)==48 and len(subs)==64 and len(macro)==8 and len(totals)==8
for z in metrics:near({k:v for k,v in z.items() if k not in ('arm','mode','role')},metric([x for x in outputs if (x['arm'],x['mode'],x['role'])==(z['arm'],z['mode'],z['role'])]))
for z in subs:near({k:v for k,v in z.items() if k not in ('arm','mode','role','subset')},metric([x for x in outputs if (x['arm'],x['mode'],x['role'],x['subset'])==(z['arm'],z['mode'],z['role'],z['subset'])]))
def get(a,m,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g))
for z in macro:assert z['source_macro_CER']==float(np.mean([get(z['arm'],z['mode'],g)['CER'] for g in groups]))
backgrounds=['reused_letter_free_background','prospective_Gaussian_background']
for z in totals:assert z['nonempty_outputs']==sum(get(z['arm'],z['mode'],g)['nonempty_outputs'] for g in backgrounds) and z['decoded_codepoints']==sum(get(z['arm'],z['mode'],g)['decoded_codepoints'] for g in backgrounds)
correspondence=all(get('paired_'+kind,'beam32',g)['CER']<get('mispaired_'+kind,'beam32',g)['CER'] for kind in ('zero','length') for g in groups);fit=all(get('paired_length','beam32',g)['CER']<=.5 for g in groups);refusal=all(get('paired_length',m,g)['nonempty_outputs']==0 for m in ('greedy','beam32') for g in backgrounds);improvement=all(get('paired_length','beam32',g)['CER']<get('paired_zero','beam32',g)['CER'] for g in groups);expected=dict(full_budget_completed=True,completed_rounds=600,updates_per_arm=38400,total_updates=153600,outputs=2048,emission_matrices=1024,primary_correspondence_pass=correspondence,source_fit_pass=fit,generated_background_refusal_pass=refusal,primary_count_feedback_improvement_pass=improvement,joint_engineering_pass=correspondence and fit and refusal and improvement,parameter_count_per_arm=7696,initial_seed=191003,fixed_span=15,zero_weight=0.,length_weight=.25,rows=176,original92retained=True,added84retained=True,source_labels_changed=False,canonical_C_tensor_layout=True,width_augmentation_applied=True,balanced_sample_counts={g:sum(counts[k] for k in values) for g,values in groups.items()},adaptive_FIT_only=True,CAL_FINAL_native_unselected_author_test_exposed=False,physical_glyph_truth_certified=False);assert load(O/'summary.json')==expected;oldO=Path('results/E198/v1');baseline_updates=0
with gzip.open(O/'updates.jsonl.gz','rt',encoding='utf8') as f:new=[json.loads(x) for x in f if '_zero' in json.loads(x)['arm']]
with gzip.open(oldO/'updates.jsonl.gz','rt',encoding='utf8') as f:old=[json.loads(x) for x in f if '_wide' in json.loads(x)['arm']]
assert len(new)==len(old)==76800
for a,b in zip(new,old):
 b={**b,'arm':b['arm'].replace('_wide','_zero',1)};assert a==b;baseline_updates+=1
for n in range(0,601,20):
 with np.load(O/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as a,np.load(oldO/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as b:
  for k in a.files:
   if '_zero_' in k:np.testing.assert_array_equal(a[k],b[k.replace('_zero_','_wide_',1)])
with np.load(O/'endpoint_emissions.npz',allow_pickle=False) as a,np.load(oldO/'endpoint_emissions.npz',allow_pickle=False) as b:
 for k in a.files:
  if '_zero__' in k:np.testing.assert_array_equal(a[k],b[k.replace('_zero__','_wide__',1)])
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=81,raw_literal_targets_verified=176,independent_source_views=528,original_E172_feature_arrays_equal=176,maximum_scalar_source_difference=maxsource,bit_exact_training_updates=updates,bit_exact_full_checkpoints=checks,independent_training_rasters=occurrence,bit_exact_endpoint_emissions=1024,outputs_verified=2048,independent_graph_probabilities=graphs,maximum_graph_difference=maxgraph,pruned_prefix_bounds=bounds,metrics_verified=48,subset_metrics_verified=64,prior_unique_hash_checks=len(prior),shared_Torch_primitives_and_Adam=True,shared_qualified_count_arithmetic_and_two_transfer_graph=True,independent_seed_generation=True,bit_exact_E198_zero_reproduction_updates=baseline_updates,bit_exact_E198_zero_reproduction_states=31,bit_exact_E198_zero_reproduction_emissions=512,shared_qualified_beam_algorithm_independent_probability_bounds=True,adaptive_FIT_only=True,CAL_FINAL_native_unselected_author_test_exposed=False,seconds=time.perf_counter()-start));print(load(O/'validation.json'))
