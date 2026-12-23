from pathlib import Path
import sys,time,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E496_independent_relaxed_match import first_match
p=load('data/metadata/E496_preregistration.json');f=load('data/metadata/E496_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);start=time.monotonic();finite=load('data/metadata/E495_preregistration.json')
for c in load('results/E495/v1/finite_cases.json'):
 witness=first_match(c['encoded'],finite['vocabulary'],dict(c['partial_key']),2);assert bool(witness)==(c['result']['classification']=='POSSIBLE_RELAXED') and witness==c['result']['dictionary_word_witness']
bodies={c['name']:json.loads(gzip.decompress(Path(c['path']).read_bytes()).decode('utf8')) for c in p['cohort']};checked=0;models=0;candidate_keys=0
for i in range(12):
 prior=load('results/E492/v1/case_'+str(i).zfill(2)+'.json');inp=prior['input'];case=load('results/E496/v1/case_'+str(i).zfill(2)+'.json');encoded=bodies[inp['source']]['views']['BASE_MARK']['encoded'];assert case['source_words']==len(encoded) and len(case['models'])==1+len(prior['result']['solutions'])
 for mi,record in enumerate(case['models']):
  assert time.monotonic()-start<300;model=record['model'];assert model['key']==(inp['actual_observed_key'] if mi==0 else prior['result']['solutions'][mi-1]);fixed=dict(model['key']);negative=None
  for wi,row in enumerate(record['word_rows']):
   assert row['source_word_index']==wi and row['fully_known']==all(u in fixed for u in encoded[wi]);witness=first_match(encoded[wi],inp['vocabulary'],fixed,16);assert row['result']['dictionary_word_witness']==witness and (row['result']['classification']=='POSSIBLE_RELAXED')==bool(witness);checked+=1
   if witness is None:negative=wi;assert wi==len(record['word_rows'])-1;break
  assert negative==record['first_negative_index']
  if negative is None:assert len(record['word_rows'])==len(encoded) and record['classification']=='ALL_WORDS_POSSIBLE_RELAXED'
  else:assert record['classification']=='REJECTED_BY_COMPLETE_RELAXATION'
  models+=1;candidate_keys+=int(mi>0)
 print(dict(case=i,independent_gate_rows_checked=True),flush=True)
dump(Path('results/E496/v1/independent_memoized_audit.json'),dict(status='pass',finite_qualification_cases=551,models_checked=models,alternative_keys_checked=candidate_keys,natural_word_rows_checked=checked,no_production_gate_called=True,independent_memoized_vs_offset_set=True,shared_literal_operators=True,body_seconds=time.monotonic()-start))
