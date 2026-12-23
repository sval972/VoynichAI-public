from pathlib import Path
import sys,time,hashlib,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E534_independent_relation_join import join
p=load('data/metadata/E534_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E534_solver_input_binding_v1.json')['bindings']);verify_bindings(load('data/metadata/E534_output_binding_v1.json')['bindings']);o=Path('results/E534/v1');start=time.monotonic();toy=load('results/E533/v1/complete_toy_adapter_cases.json');qualification=load(o/'complete_relabel_qualification.json');assert len(qualification)==3072;qualified=0
def raw_keys(adapter,keys):
 c={label:original for original,label in adapter['cipher_bridge']};v={label:original for original,label in adapter['plain_bridge']};return sorted([[[c[a],v[b]] for a,b in sorted(key,key=lambda pair:c[pair[0]])] for key in keys])
def check_relabel(original,adapter,seed):
 cipher_order=sorted(original['cipher_bridge'],key=lambda pair:(hashlib.sha256(f'E534_CIPHER_V1\0{seed}\0{pair[0]}'.encode()).hexdigest(),pair[0]));plain_order=sorted(original['plain_bridge'],key=lambda pair:(hashlib.sha256(f'E534_LEXICON_V1\0{seed}\0{pair[0]}'.encode()).hexdigest(),pair[0]));c={label:chr(0xE000+i) for i,(_,label) in enumerate(cipher_order)};v={label:chr(0xF0000+i) for i,(_,label) in enumerate(plain_order)};assert adapter['cipher_bridge']==[[u,c[label]] for u,label in original['cipher_bridge']] and adapter['plain_bridge']==[[u,v[label]] for u,label in original['plain_bridge']] and adapter['queries']==[''.join(c[label] for label in q) for q in original['queries']] and adapter['dictionary']==[''.join(v[label] for label in w) for w in original['dictionary']] and adapter['original_encoded_rows']==original['original_encoded_rows'] and adapter['occurrence_query_indices']==original['occurrence_query_indices']
for r in qualification:
 original=toy[r['case']];a=r['adapter'];check_relabel(original['adapter'],a,r['seed']);audit=join(a['queries'],a['dictionary'],10000,1000000,30);assert audit['status']=='COMPLETE' and raw_keys(a,audit['keys'])==sorted(original['decoded_unit_keys'])==sorted(r['decoded_unit_keys']);qualified+=1
base=load(o/'canonical_adapter_bridge.json');source=load('results/E498/v1/case_0.json')['input'];proof=load(o/'missing_word_cardinality_diagnostic.json');assert proof['omitted_literal_word']==source['actual_plaintext'][0] and proof['original_distinct_query_types']==len(base['queries']) and proof['remaining_dictionary_types']==len(base['dictionary'])-1 and proof['remaining_dictionary_types']<proof['original_distinct_query_types'];rows=[]
for identity in ['CANONICAL','HASH_00','HASH_01','HASH_02']:
 a=load(o/f'{identity}_adapter_bridge.json');core=load(o/f'{identity}_solver_input.json');assert core['queries']==a['queries'] and core['dictionary']==a['dictionary'] and set(core)=={'presentation','queries','dictionary','solution_cap','node_cap','no_truth_or_bridge_values_in_solver_input'}
 if identity!='CANONICAL':check_relabel(base,a,int(identity[-2:]))
 evaluated=load(o/f'{identity}_evaluated_result.json');audit=join(core['queries'],core['dictionary'],p['audit_state_cap'],p['audit_attempt_cap'],p['child_seconds']);dump(o/f'{identity}_independent_join.json',audit)
 if audit['status']!='COMPLETE':rows.append(dict(presentation=identity,status='INCOMPLETE_AUDIT'));continue
 keys=raw_keys(a,audit['keys'])
 if evaluated['status']=='COMPLETE':assert keys==load(o/f'{identity}_decoded_raw_unit_keys.json') and source['actual_observed_key'] in keys and load('results/E500/v1/admissible_countermodels.json')[0]['full_key'] in keys
 elif (o/f'{identity}_decoded_raw_unit_keys.json').exists():assert all(k in keys for k in load(o/f'{identity}_decoded_raw_unit_keys.json'))
 if (o/f'{identity}_word_reading_ledger.json').exists():
  producer_keys=load(o/f'{identity}_decoded_raw_unit_keys.json');ledger=load(o/f'{identity}_word_reading_ledger.json');assert len(ledger)==718
  for wi,row in enumerate(ledger):
   options=sorted({''.join(dict(k)[u] for u in source['encoded'][wi]) for k in producer_keys});assert row['readings']==options and row['unanimous']==(len(options)==1) and row['unanimous_reading_correct']==((options[0]==source['actual_plaintext'][wi]) if len(options)==1 else None)
 rows.append(dict(presentation=identity,status='PASS_INDEPENDENT_COMPLETE_JOIN',complete_model_keys=len(keys)));print(rows[-1],flush=True)
dump(o/'independent_full_fixed_unit_audit.json',dict(status='pass' if all(r['status']=='PASS_INDEPENDENT_COMPLETE_JOIN' for r in rows) else 'incomplete',toy_relabel_cases_checked=qualified,presentations=rows,independent_fixed_order_join=True,source_unitizer_given=True,no_native_or_protected_values=True,seconds=time.monotonic()-start))
