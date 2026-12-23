from pathlib import Path
import sys,json,unittest,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.statistics.naibbe_table_audit import source_functions,Rows
from src.statistics.naibbe_source_paths import qualified_choices,plans_for,decisions,table_prefix,path_mass,encoder_env,ScriptedRandom
O=Path('results/E203/v2');r=load('data/metadata/E203_preregistration_v2.json');assert not (O/'witnesses.json').exists()
for group in ('inputs','code'):
 for p,h in r[group].items():assert sha(p)==h
q=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_naibbe_table_audit','tests.test_naibbe_join_controls','tests.test_naibbe_source_paths']));assert q.wasSuccessful() and q.testsRun==58
start=time.perf_counter();u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf8').splitlines()];choices=qualified_choices(u,b);cases=load('results/E202/v1/summary.json')['first20_counterexamples']['inverse_nonunique'];assert len(cases)==20 and len({x['case_index'] for x in cases})==20;rows=load('results/E201/v1/table_rows.json');mapping={x['code']:x['glyphs'] for x in rows};dec=source_functions('data/raw/LR007_naibbe/v2_sources/09_decrypt_naibbe.py',['_uniq','build_reverse_mappings','decrypt_naibbe_token','decrypt_compound_token']);maps=dec['build_reverse_mappings'](Rows(rows));records=[];runs=0
for case in cases:
 plans=plans_for(case['ciphertext'],choices);assert len(plans)>=2 and sorted(plans)==sorted(set(case['one_token_readings']+case['two_token_readings']));result=[]
 for text,plan in plans.items():
  sources=[]
  for name,file in [('v1','06_naibbe.py'),('v2','07_naibbe_v2.py')]:
   values,otherprob=decisions(plan);rng=ScriptedRandom(values,table_prefix(plan));e=encoder_env('data/raw/LR007_naibbe/v2_sources/'+file,rng);assert e['RESPACING']==17 and e['UNAMBIGUOUS'] is True and e['SPACE_REMOVAL_RATE']==.03 and e['USE_78_CARD_DECK'] is (name=='v2');e['placeholder_to_glyph']=mapping;e['unigram_glyphs']={x['glyphs'] for x in rows if x['code'].startswith('unigram_')};tables=e['generate_placeholder_tables']()
   if name=='v2':e['bigram_catalog']=e['build_bigram_catalog'](e['ALPHABET'],e['TABLES'],mapping)
   cleaned=e['clean_line'](text);assert cleaned==text;tokens=e['encrypt_naibbe'](cleaned,tables,mapping,use_78=e['USE_78_CARD_DECK'],pre_plaintext_file=None);assert tokens==[x['ciphertext'] for x in plan];joined=e['respace_line'](' '.join(tokens),e['SPACE_REMOVAL_RATE']);assert joined==case['ciphertext'] and e['ambiguity_retries']==0;rng.finish();mass=path_mass(plan,e['CARD_WEIGHTS'][e['USE_78_CARD_DECK']]);assert mass>0;decoded=dec['decrypt_naibbe_token'](joined,*maps,basic=True,compound=True);assert decoded==case['published_rendered'];sources.append(dict(source=name,default_deck_cards=sum(e['CARD_WEIGHTS'][e['USE_78_CARD_DECK']].values()),plaintext=text,normalized=text,ciphertext_tokens=tokens,ciphertext=joined,decoder_rendered=decoded,ambiguity_retries=e['ambiguity_retries'],RNG_trace=rng.trace,path_mass_numerator=mass.numerator,path_mass_denominator=mass.denominator,selected_source_functions_only=True));runs+=1
  result.append(dict(plaintext=text,plan=plan,sources=sources))
 records.append(dict(case_index=case['case_index'],ciphertext=case['ciphertext'],E202_known_truth=case['truth'],E202_decoder_rendered=case['published_rendered'],distinct_plaintext_streams=len(plans),alternatives=result))
dump(O/'witnesses.json',records);summary=dict(witness_cases=20,distinct_alternative_plans=sum(x['distinct_plaintext_streams'] for x in records),source_encoder_runs=runs,source_versions=['v1','v2'],gates=dict(twenty_fixed_witness_cases=True,every_case_multiple_distinct_streams=True,all_plans_source_reachable=True,all_selected_paths_positive_mass=True,all_shared_decoder_outputs_match=True),outcome_informed_constructive_verification=True,empirical_frequency_or_language_posterior=False,new_native_or_corpus_exposure=False);summary['joint_constructive_pass']=all(summary['gates'].values());dump(O/'summary.json',summary);dump(O/'execution.json',dict(seconds=time.perf_counter()-start,fixtures=58));print(summary)
