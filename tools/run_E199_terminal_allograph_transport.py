"""E199 fixed terminal-allograph transport on already-exposed reference text."""
from pathlib import Path
import sys,time,json,gzip,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.seedling_reference import reference_views
from src.statistics.terminal_allograph_transport import select_top5,encode_words,exact_features,change_audit
from src.statistics.seedling_known_source import METHODS,score_matrices,decide,feature_counts
from src.imaging.native_checkpoint_io import native_verified_npz
SCENARIOS=('MONO','TOP5_QUERY_ONLY','ALL_QUERY_ONLY','TOP5_BOTH','ALL_BOTH')
O=Path('results/E199/v1');r=load('data/metadata/E199_preregistration.json');assert not (O/'corpus_rows.jsonl.gz').exists();start=time.perf_counter()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];qualification=load(O/'qualification_validation.json');assert qualification['status']=='pass' and qualification['verifier_sha256']==sha('tools/verify_E199_terminal_allograph_transport.py') and qualification['source_features_not_accessed'];old=[json.loads(line) for line in gzip.decompress(Path('results/E193/v1/reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines()];rows=[];F={s:dict(reference=[],query=[]) for s in SCENARIOS};ledger=[];maxoldlength=0
for i,z in enumerate(old):
 text=''.join(z['reference_decoding'][k]['text'] for k in ('DOCUMENTARY_HEADER_REFERENCE','REFERENCE_TRAIN'));words=reference_views(text)[0]['LETTER_RUN_NFC_LOWER'];plain=[[ord(c)+1 for c in w] for w in words];cut=3*len(words)//4;reference=plain[:cut];query=plain[cut:];top5=select_top5(reference);variants={};audits={}
 for scenario in SCENARIOS:
  ref_selection=top5 if scenario=='TOP5_BOTH' else None if scenario=='ALL_BOTH' else [];query_selection=[] if scenario=='MONO' else top5 if scenario.startswith('TOP5') else None;ref=encode_words(reference,ref_selection);q=encode_words(query,query_selection);variants[scenario]=dict(reference=ref,query=q);audits[scenario]={}
  for role,a,b,selection in [('reference',reference,ref,ref_selection),('query',query,q,query_selection)]:
   audit=change_audit(a,b,selection);features=exact_features(b);base=exact_features(a);assert features['integer_length']==base['integer_length'] and features['length']==base['length'] and features['long_excluded']==base['long_excluded'];assert (features['integer_pattern']!=base['integer_pattern'])==(audit['changed_retained_pattern_words']>0);before=sum(len(k.split(','))*v for k,v in base['integer_pattern'].items());after=sum(len(k.split(','))*v for k,v in features['integer_pattern'].items());assert after-before==audit['changed_retained_pattern_words'];F[scenario][role].append(features);audits[scenario][role]=audit
  if scenario=='MONO':
   for role,seq in [('reference',words[:cut]),('query',words[cut:])]:
    original=feature_counts(seq);new=F[scenario][role][-1];assert original['pattern']==new['pattern'] and original['frequency']==new['frequency'];difference=max((abs(original['length'].get(k,0)-new['length'].get(k,0)) for k in set(original['length'])|set(new['length'])),default=0);assert difference<=2e-15;maxoldlength=max(maxoldlength,difference)
 row=dict(member_index=i,name=z['name'],truth=z['literal_base_id'],literal_variant_suffix=z['literal_variant_suffix'],allowed_prefix_sha256=hashlib.sha256(text.encode('utf8')).hexdigest(),allowed_word_count=len(words),reference_word_range=[0,cut],query_word_range=[cut,len(words)],reference_plain=reference,query_plain=query,top5_selection=top5,scenarios=variants,audits=audits,CAL_FINAL_or_native_used=False);rows.append(row);ledger.append({k:row[k] for k in ('member_index','name','truth','allowed_prefix_sha256','allowed_word_count','reference_word_range','query_word_range','top5_selection')})
assert len(rows)==388;names=[z['name'] for z in rows];bases=[z['truth'] for z in rows];(O/'corpus_rows.jsonl.gz').write_bytes(gzip.compress(''.join(json.dumps(z,separators=(',',':'))+'\n' for z in rows).encode('utf8'),mtime=0));dump(O/'role_ledger.json',ledger);dump(O/'features.json',F);configs={};matrices={}
for scenario in SCENARIOS:
 scores=score_matrices(F[scenario]['query'],F[scenario]['reference'])
 for method in METHODS:
  a=scores[method];key=scenario+'__'+method;matrices[key]=a;records=[]
  for i,z in enumerate(rows):
   d=decide(a[i],names,bases);records.append(dict(name=z['name'],truth=z['truth'],query_tokens=len(z['query_plain']),decision=d,correct=d['prediction']==z['truth']))
  correct=sum(z['correct'] for z in records);groups=sorted(set(bases));macro=sum(sum(z['correct'] for z in records if z['truth']==b)/sum(z['truth']==b for z in records) for b in groups)/len(groups);summary=dict(nominal_queries=388,scorable_queries=sum(z['decision']['scorable'] for z in records),correct_base_ID_queries=correct,nominal_accuracy=correct/388,equal_base_ID_macro_accuracy=macro,unresolved_scorable=sum(z['decision']['scorable'] and z['decision']['prediction'] is None for z in records));configs[key]=dict(scenario=scenario,method=method,summary=summary,rows=records);print(dict(configuration=key,summary=summary,seconds=time.perf_counter()-start),flush=True)
 for role in ('reference','query'):
  for a,b in zip(F[scenario][role],F['MONO'][role]):assert a['length']==b['length']
 npkey='MONO__LENGTH_ONLY';npkey_scenario=scenario+'__LENGTH_ONLY'
 if scenario!='MONO':
  import numpy as np
  np.testing.assert_array_equal(matrices[npkey],matrices[npkey_scenario]);assert configs[npkey]['rows']==configs[npkey_scenario]['rows']
 if time.perf_counter()-start>1800:dump(O/'incomplete.json',dict(stage='scenarios',reason='fixed1800secondcap',last_scenario=scenario));sys.exit(2)
paired=[]
for scenario in SCENARIOS[1:]:
 for method in METHODS:
  a=configs['MONO__'+method]['rows'];b=configs[scenario+'__'+method]['rows'];paired.append(dict(scenario=scenario,method=method,baseline_correct_changed_wrong=sum(x['correct'] and not y['correct'] for x,y in zip(a,b)),baseline_wrong_changed_correct=sum(not x['correct'] and y['correct'] for x,y in zip(a,b)),same_unique_prediction=sum(x['decision']['prediction'] is not None and x['decision']['prediction']==y['decision']['prediction'] for x,y in zip(a,b))))
def count(s):return configs[s+'__ORIGINAL_PATTERN']['summary']['correct_base_ID_queries']
summary=dict(nominal_members=388,literal_base_ids=len(set(bases)),source_view='LETTER_RUN_NFC_LOWER',reference_fraction='floor3N/4',scenarios={k:v['summary'] for k,v in configs.items()},paired_correctness_changes=paired,primary_ALL_query_pattern_degrades=count('ALL_QUERY_ONLY')<count('MONO'),secondary_TOP5_query_pattern_degrades=count('TOP5_QUERY_ONLY')<count('MONO'),secondary_ALL_both_pattern_restores=count('ALL_BOTH')>count('ALL_QUERY_ONLY'),all_length_matrices_bit_exact=True,feature_cases=388*5*2,score_values=388*388*5*3,maximum_baseline_length_equation_difference=maxoldlength,terminal_symbols_not_unique_language_evidence=True,reused_reference_only_exploration=True,CAL_FINAL_native_used=False,threshold_or_native_language_prediction=None,seconds=time.perf_counter()-start);native_verified_npz(O/'score_matrices.npz',matrices);dump(O/'configurations.json',configs);dump(O/'summary.json',summary);print(dict(status='complete_pending_independent_audit',seconds=summary['seconds']),flush=True)
