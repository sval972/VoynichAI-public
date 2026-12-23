from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,struct,zlib,re,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.check_qualified_source_independently import check
O=Path('results/E166/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E166_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert x.returncode==0 and 'Ran 107 tests' in x.stderr
cohort=load('results/E159/v1/selected_cohort.json');fit=[z for z in cohort if z['role']=='CAL'];expected=[(f'cal{i:02d}_{kind}',z['source'][entry]) for i,z in enumerate(fit,1) for kind,entry in [('xml','XML_entry'),('image','JPEG_entry')]]
a=load(O/'acquisition.json');ex=load('data/metadata/E166_exposure.json');records=load(O/'acquired_sources.json') if (O/'acquired_sources.json').exists() else [];s=load(O/'qualification_summary.json');attempts=a['attempts'];members=a['members'];assert len(attempts)<=8 and a['reserved_request_bytes']==sum(t['byte_cap'] for t in attempts)<=6000000 and a['body_bytes']==sum(t.get('body',{}).get('bytes',0) for t in attempts)<=6000000 and a['normal_TLS'];assert r['frozen_utc']<ex['started_utc']<=a['started_utc']<a['finished_utc'];assert ex['scope']=='E159CALonly fixed four E165round800 arms' and ex['frozen_cohort_sha256']==sha('results/E159/v1/selected_cohort.json') and not ex['FINAL_unselected_author_test_native_exposed'] and ex['CAL_exposure_started'] and ex['model_updates']==0 and ex['pre_acquisition_weight_sha256']==r['model_sha256'] and not ex['source_labels_edited'] and not ex['policy_gates_upgraded']
for t in attempts:
 start,end=t['range'];assert t['byte_cap']==end-start+1<=10000000
 for k in ('body','headers'):
  if k in t:assert sha(t[k]['path'])==t[k]['sha256'] and Path(t[k]['path']).stat().st_size==t[k]['bytes']
checks=[]
for number,m in enumerate(members):
 stem,e=expected[number];assert m['stem']==stem and m['entry']==e and m['bytes']==e['bytes'] and sha(m['path'])==m['sha256'];t,u=attempts[2*number:2*number+2];assert t['stem']==stem+'_header' and u['stem']==stem+'_payload' and t['range']==[e['offset'],e['offset']+29]
 parts=[]
 for v in (t,u):
  assert v['exit_code']==0 and v['response'].startswith('206 ') and v['body']['bytes']==v['byte_cap'];hh=Path(v['headers']['path']).read_text();cr=re.findall(r'(?im)^content-range:\s*bytes ([0-9]+)-([0-9]+)/([0-9]+)',hh);assert tuple(map(int,cr[-1]))==(*v['range'],546198414);assert v['response_header_blocks']==len(re.findall(r'(?im)^HTTP/\S+\s+\d{3}',hh));parts.append(Path(v['body']['path']).read_bytes())
 h=struct.unpack('<4s5H3I2H',parts[0]);assert h[0]==b'PK\x03\x04' and (h[2],h[3],h[6],h[7],h[8])==(e['flags'],e['method'],e['crc32'],e['compressed_bytes'],e['bytes']);n,extra=h[-2:];payload=parts[1];assert payload[:n].decode('utf-8' if e['flags']&2048 else 'cp437')==e['path'];assert u['range']==[e['offset']+30,e['offset']+30+n+extra+e['compressed_bytes']-1];compressed=payload[n+extra:];assert len(compressed)==e['compressed_bytes']
 if e['method']==8:
  z=zlib.decompressobj(-15);decoded=z.decompress(compressed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail
 else:assert e['method']==0;decoded=compressed
 assert decoded==Path(m['path']).read_bytes() and len(decoded)==e['bytes'] and zlib.crc32(decoded)==e['crc32'];checks.append({'stem':stem,'bytes':len(decoded)})
qualified=[]
for i,rec in enumerate(records,1):
 z=fit[i-1];assert rec['source_id']==f'cal{i:02d}' and rec['documentary_key']==z['exact_documentary_key'] and rec['role']=='CAL' and rec['original_author_role']==z['source']['author_role']=='train' and not rec['pixels_visually_reviewed'];assert rec['XML']==members[2*(i-1)] and rec['JPEG']==members[2*(i-1)+1]
 p=O/rec['source_id']
 if (p/'summary.json').exists():
  frame=load(p/'source_frame.json');assert frame['frame_ready'] and frame['header']['filename_for_join']==Path(z['source']['JPEG_entry']['path']).name and frame['header']['unit_for_comparison']=='pixel';q=check(rec['XML']['path'],rec['JPEG']['path'],p);qualified.append(q);print(dict(source=rec['source_id'],independent=q),flush=True)
full=a['status']=='complete' and len(members)==4 and len(qualified)==2 and s['failure'] is None;assert s['full_acquisition_and_qualification']==full;ss=load(O/'source_summaries.json') if (O/'source_summaries.json').exists() else [];assert s['ready_rows_total']==sum(q['ready_features'] for q in qualified) and s['ready_rows_per_source']=={q['source_id']:q['ready_rows'] for q in ss} and s['ready_reference_characters']==sum(q['ready_reference_characters'] for q in ss);gate=full and all(q['ready_features']>=5 for q in qualified);assert s['qualification_gate_pass']==gate and not s['source_truth_or_rights_certified'] and ex['sources']==records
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
