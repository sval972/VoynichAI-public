"""Independent generated folios, entropy-based association and every whole-folio permutation."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,math,time,subprocess
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E178/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E178_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_folio_confounds'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 9 tests' in q.stderr
matrices=(((12,12),(12,12)),((24,0),(0,24)),((23,1),(1,23)),((16,16),(0,16)));names=('crossed','exact_confounded','near_confounded','partial');records=load(O/'cohorts.json');assert len(records)==160;maximum=0.;permutations=0;tokens=0;started=time.perf_counter();checked=[]
def entropy(values):
 N=sum(float(v) for v in values)
 return -sum((float(v)/N)*math.log2(float(v)/N) for v in values if v>0) if N else 0.
def information(hist,categories,indices):
 table=np.zeros((2,64),dtype=np.int64)
 for f in indices:table[int(categories[f])]+=hist[f]
 return max(0.,entropy(table.sum(axis=1))+entropy(table.sum(axis=0))-entropy(table.flatten()))
def calculate(hist,hand,category):
 marginal=information(hist,category,range(48));N=float(hist.sum());conditional=0.
 for h in (0,1):
  idx=[i for i in range(48) if int(hand[i])==h];mass=float(sum(hist[i].sum() for i in idx));conditional+=mass/N*information(hist,category,idx)
 return marginal,conditional
for index,z in enumerate(records):
 m=index//40;strength_index=(index%40)//20;replicate=index%20;strength=(0.,.25)[strength_index];seed=178001+10000*m+1000*strength_index+replicate;assert z['cohort']==index and z['matrix_index']==m and z['matrix']==names[m] and z['strength_index']==strength_index and z['strength']==strength and z['replicate']==replicate and z['seed']==seed and z['permutation_seed']==1789000+index and z['folios']==48 and z['tokens']==9600 and sha(z['path'])==z['sha256'];F=np.load(z['path']);rng=np.random.default_rng(seed);H=[];S=[];raw=[];probs=[]
 for h in (0,1):
  for s in (0,1):
   p=np.asarray([(1-strength)*(.9/32 if k//32==h else .1/32)+strength*(.9/32 if k%2==s else .1/32) for k in range(64)])
   for f in range(matrices[m][h][s]):H.append(h);S.append(s);raw.append(rng.choice(64,size=200,p=p).astype(np.uint8));probs.append(p)
 H=np.asarray(H,dtype=np.uint8);S=np.asarray(S,dtype=np.uint8);raw=np.stack(raw);fold=np.arange(48,dtype=np.uint8)%3;hist=np.zeros((48,64),dtype=np.uint16)
 for f in range(48):
  for k in raw[f]:hist[f,int(k)]+=1
 for key,expected in (('tokens',raw),('hist',hist),('hand',H),('category',S),('fold',fold),('probabilities',np.stack(probs))):np.testing.assert_array_equal(F[key],expected)
 tokens+=raw.size;support=[]
 for h in (0,1):
  cells=[]
  for s in (0,1):idx=[i for i in range(48) if H[i]==h and S[i]==s];cells.append(dict(category=s,groups=len(idx),folds=sorted(set(int(fold[i]) for i in idx))))
  support.append(dict(hand=h,cells=cells,ready=all(q['groups']>=5 and len(q['folds'])>=3 for q in cells)))
 assert z['support']==support and z['all_hands_support_ready']==all(q['ready'] for q in support);observed=calculate(hist,H,S);d=max(abs(observed[0]-z['observed_marginal_information_bits']),abs(observed[1]-z['observed_conditional_information_bits']));maximum=max(maximum,d);assert d<=1e-10;rng=np.random.default_rng(1789000+index);globals=[];conditionals=[]
 for p in range(199):
  gl=rng.permutation(S);cl=S.copy()
  for h in (0,1):idx=np.asarray([i for i in range(48) if H[i]==h]);cl[idx]=rng.permutation(S[idx])
  np.testing.assert_array_equal(gl,F['global_permuted_labels'][p]);np.testing.assert_array_equal(cl,F['conditional_permuted_labels'][p]);global_value=calculate(hist,H,gl)[0];conditional_value=calculate(hist,H,cl)[1];d=max(abs(global_value-F['global_statistics'][p]),abs(conditional_value-F['conditional_statistics'][p]));assert d<=1e-10;maximum=max(maximum,d);globals.append(global_value);conditionals.append(conditional_value);permutations+=2
 gt=sum(v>=observed[0]-1e-12 for v in globals);ct=sum(v>=observed[1]-1e-12 for v in conditionals);assert z['global_tail']==gt and z['conditional_tail']==ct and z['global_p']==(1+gt)/200 and z['conditional_p']==(1+ct)/200;checked.append(dict(cohort=index,global_tail=gt,conditional_tail=ct))
 if (index+1)%20==0:print(dict(cohorts_verified=index+1,total=160,seconds=time.perf_counter()-started),flush=True)
assert tokens==1536000 and permutations==63680;aggregates=[]
for m in names:
 for strength in (0.,.25):
  selected=[z for z in records if z['matrix']==m and z['strength']==strength];aggregates.append(dict(matrix=m,strength=strength,cohorts=20,global_detections=sum(z['global_p']<=.05 for z in selected),conditional_detections=sum(z['conditional_p']<=.05 for z in selected),ready_hand_contrasts=sum(z['ready'] for z in selected[0]['support']),all_hands_support_ready=all(z['all_hands_support_ready'] for z in selected),minimum_global_p=min(z['global_p'] for z in selected),maximum_global_p=max(z['global_p'] for z in selected),minimum_conditional_p=min(z['conditional_p'] for z in selected),maximum_conditional_p=max(z['conditional_p'] for z in selected)))
assert load(O/'aggregates.json')==aggregates
def a(m,strength):return next(z for z in aggregates if z['matrix']==m and z['strength']==strength)
exact=all(abs(z['observed_conditional_information_bits'])<=1e-12 and z['conditional_p']==1 and not z['all_hands_support_ready'] for z in records if z['matrix']=='exact_confounded');marginal=a('exact_confounded',0.)['global_detections']>=18;power=a('crossed',.25)['conditional_detections']>=18;null=a('crossed',0.)['conditional_detections']<=5;overlap=all(z['ready_hand_contrasts']=={'crossed':2,'exact_confounded':0,'near_confounded':0,'partial':1}[z['matrix']] for z in aggregates);assert load(O/'summary.json')==dict(cohorts=160,generated_folios=7680,generated_tokens=1536000,permutation_statistics=63680,exact_confounding_prediction_pass=exact,marginal_hand_only_detection_prediction_pass=marginal,crossed_added_effect_detection_prediction_pass=power,crossed_hand_only_detection_prediction_pass=null,support_prediction_pass=overlap,all_illustrative_predictions_pass=exact and marginal and power and null and overlap,semantic_or_language_evidence=False,manuscript_content_parsed=False);prior=prior_checks();lr=load('results/LR003/report_artifact_manifest.json');
for p,h in lr['hashes'].items():assert sha(p)==h

dump(O/'independent_tail_checks.json',checked);dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=9,cohorts_verified=160,generated_tokens_verified=tokens,permutation_statistics_verified=permutations,p_values_verified=320,support_hand_contrasts_verified=320,aggregates_verified=8,maximum_entropy_vs_joint_difference=maximum,prior_unique_hash_checks=len(prior),LR003_source_hashes_verified=len(lr['hashes']),manuscript_content_parsed=False));print(load(O/'validation.json'))
