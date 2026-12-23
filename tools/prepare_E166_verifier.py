from pathlib import Path
s=Path('tools/verify_broader_fit_sources.py').read_text(encoding='utf-8-sig');s=s.replace("O=Path('results/E160/v1');r=load('data/metadata/E160_preregistration.json');", "O=Path('results/E166/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E166_preregistration.json');")
a=s.index('x=subprocess.run(');b=s.index('\ncohort=',a)
s=s[:a]+"x=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert x.returncode==0 and 'Ran 107 tests' in x.stderr"+s[b:]
s=s.replace("z['role']=='FIT'","z['role']=='CAL'").replace("f'fit{i:02d}","f'cal{i:02d}").replace("load('data/metadata/E160_exposure.json')","load('data/metadata/E166_exposure.json')").replace("s=load(O/'summary.json')","s=load(O/'qualification_summary.json')").replace('len(attempts)<=16','len(attempts)<=8').replace('<=16000000','<=6000000').replace("ex['scope']=='E159FITonly'","ex['scope']=='E159CALonly fixed four E165round800 arms'").replace("not ex['CAL_FINAL_author_test_native_exposed']","not ex['FINAL_unselected_author_test_native_exposed'] and ex['CAL_exposure_started'] and ex['model_updates']==0 and ex['pre_acquisition_weight_sha256']==r['model_sha256']").replace("rec['role']=='FIT'","rec['role']=='CAL'")
a=s.index("full=a['status']=='complete'")
s=s[:a]+"""full=a['status']=='complete' and len(members)==4 and len(qualified)==2 and s['failure'] is None;assert s['full_acquisition_and_qualification']==full;ss=load(O/'source_summaries.json') if (O/'source_summaries.json').exists() else [];assert s['ready_rows_total']==sum(q['ready_features'] for q in qualified) and s['ready_rows_per_source']=={q['source_id']:q['ready_rows'] for q in ss} and s['ready_reference_characters']==sum(q['ready_reference_characters'] for q in ss);gate=full and all(q['ready_features']>=5 for q in qualified);assert s['qualification_gate_pass']==gate and not s['source_truth_or_rights_certified'] and ex['sources']==records
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np,json,time
from tools.source2_verification_helpers import graph_probability,greedy,distance,metric,near
from src.imaging.ctc_prefix_beam import prefix_beam
alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None};rows={};white={};manifest=[]
if gate:
 for source in ('cal01','cal02'):
  P=O/source;F=np.load(P/'features.npz')
  for c in load(P/'line_contract.json'):
   if not c['evaluation_ready']:continue
   key=f'{source}:{c["index"]:03d}';X=F[c['feature_key']];target=[mapping[k] for k in c['target_codepoints']];rows[key]=dict(X=X,target=target,role=source);W=np.zeros_like(X);W[:,-1]=1;white['matched_white:'+key]=dict(X=W,target=[],role='matched_white:'+source);manifest.append(dict(index=key,source=source,source_line_index=c['index'],feature_key=c['feature_key'],feature_source=(P/'features.npz').as_posix(),T=len(X),target_codepoints=c['target_codepoints'],role='CAL'))
assert load(O/'evaluation_manifest.json')==manifest;assert sha(r['model_path'])==r['model_sha256'];archive=np.load(r['model_path']);arms=r['model_arms'];allrows={**rows,**white};expected=[(a,m,k) for a in arms for m in ('greedy','beam32') for k in allrows];outputs=[json.loads(s) for s in (O/'final_outputs.jsonl').read_text().splitlines()];assert [(z['arm'],z['mode'],z['index']) for z in outputs]==expected[:len(outputs)];probs=0;bounds=0;started=time.perf_counter()
for n,z in enumerate(outputs,1):
 row=allrows[z['index']];h=np.tanh(np.dot(row['X'],archive[z['arm']+'_W1']));a=np.dot(np.concatenate([h,np.ones((len(h),1))],axis=1),archive[z['arm']+'_W2']);pred=[mapping[c] for c in z['predicted_codepoints']];assert z['role']==row['role'] and z['target_codepoints']==[alphabet[k] for k in row['target']] and z['target_length']==len(row['target']) and z['decoded_length']==len(pred) and z['edit_errors']==distance(row['target'],pred);assert abs(z['reference_CTC_loss']+graph_probability(a,row['target']))<1e-8 and abs(z['exact_selected_log_probability']-graph_probability(a,pred))<1e-8;probs+=2
 if z['mode']=='greedy':assert pred==greedy(a) and z['beam'] is None
 else:
  beam=prefix_beam(a,32);assert pred==beam['labels']==z['beam']['labels'] and abs(beam['stored_log_probability']-z['beam']['stored_log_probability'])<1e-8
  for item in z['beam']['hypotheses']:assert item['stored_log_probability']<=graph_probability(a,item['labels'])+1e-8;bounds+=1
 if n%64==0:print(dict(verified_outputs=n,total=len(outputs),seconds=time.perf_counter()-started),flush=True)
metrics=load(O/'metrics.json');assert len(metrics)==32
for m in metrics:near({k:v for k,v in m.items() if k not in ('arm','mode','role')},metric([z for z in outputs if (z['arm'],z['mode'],z['role'])==(m['arm'],m['mode'],m['role'])]))
def m(a,mode,role):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,mode,role))
complete=gate and len(outputs)==len(expected);macro=load(O/'macro_metrics.json');assert len(macro)==8
for z in macro:
 val=float(np.mean([m(z['arm'],z['mode'],g)['CER'] for g in ('cal01','cal02')])) if complete else None
 if val is None:assert z['source_macro_CER'] is None
 else:assert abs(z['source_macro_CER']-val)<1e-12
mac={a:next(z['source_macro_CER'] for z in macro if z['arm']==a and z['mode']=='beam32') for a in arms};reading=complete and all(m('paired_4','beam32',g)['CER']<=.5 and m('paired_4','beam32',g)['CER']<m('mispaired_4','beam32',g)['CER'] for g in ('cal01','cal02'));null=complete and all(m('paired_4',mode,g)['nonempty_outputs']==0 for mode in ('greedy','beam32') for g in ('matched_white:cal01','matched_white:cal02'));tradeoff=complete and mac['paired_4']<=mac['paired_1']+.05;summary=load(O/'summary.json');assert summary['full_evaluation_completed']==complete and summary['qualification_gate_pass']==gate and summary['ready_rows']==len(rows) and summary['outputs']==len(outputs) and summary['planned_outputs']==len(expected) and summary['reading_prediction_pass']==reading and summary['matched_white_prediction_pass']==null and summary['primary_transport_prediction_pass']==(reading and null) and summary['secondary_reading_cost_prediction_pass']==tradeoff and summary['model_updates']==0 and summary['CAL_exposed']==bool(attempts) and not summary['FINAL_unselected_author_test_native_exposed'] and not summary['source_glyph_truth_certified'];before=load(O/'pre_acquisition_model_freeze.json');after=load(O/'post_evaluation_model_check.json');assert before['model_sha256']==after['model_sha256']==sha(r['model_path'])==r['model_sha256'] and before['created_utc']<ex['started_utc'] and before['all_four_arms_retained'] and before['source_contents_and_pixels_unopened'] and after['unchanged'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=107,original_members_independently_verified=checks,qualified_sources_independently_verified=qualified,outputs_verified=len(outputs),metrics_verified=32,independent_graph_probabilities=probs,pruned_prefix_bounds=bounds,prior_unique_hash_checks=len(prior),CAL_exposed=bool(attempts),FINAL_unselected_author_test_native_exposed=False,model_updates=0));print(load(O/'validation.json'))
"""
# Set thread limits before the independent qualification imports NumPy.
s=s.replace('import sys,struct,zlib,re,subprocess','import os\nos.environ[\'OPENBLAS_NUM_THREADS\']=\'1\';os.environ[\'OMP_NUM_THREADS\']=\'1\'\nimport sys,struct,zlib,re,subprocess')
Path('tools/verify_E166_CAL_transport.py').write_text(s,encoding='utf-8');compile(s,'tools/verify_E166_CAL_transport.py','exec')
