from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
from collections import Counter
from fractions import Fraction as F
import sys,json,gzip,time,random,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E212_context_helpers_v2 import *
from tools.run_E211_context_graph import serialize
O=Path('results/E212/v2');r=load('data/metadata/E212_preregistration_v2.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
assert sha(r['protocol'])==r['sha256'] and not (O/'models_frozen.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E212_context_helpers','tests.test_context_reading_graph','tests.test_E212_version_configuration_v2'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 44 tests' in q.stderr
roles=load(O/'roles_frozen.json');start=time.perf_counter();fit={};audit=[]
for lang in ('LA','EN'):
 permitted=set(roles[lang]['context_fit']);remaining=100000;parts=[];rows=[]
 for p in readgz(f'results/E087/v1/{lang}/paragraph_spans.jsonl.gz'):
  assert p['usage']=='fit'
  if p['group'] not in permitted:continue
  text,ids=paragraph(p)
  if not text:continue
  used=text[:remaining];parts.append(used);rows.append(dict(language=lang,group=p['group'],paragraph_id=p['paragraph_id'],source_paragraph_stream_sha256=sha256(text.encode()).hexdigest(),eligible_span_ids=ids,used_characters=len(used),source_characters=len(text),truncated=len(used)<len(text)))
  remaining-=len(used)
  if not remaining:break
 assert remaining==0,(lang,remaining)
 fit[lang]=counts(parts);savegz(O/f'context_fit_{lang}.jsonl.gz',rows)
dump(O/'context_counts.json',fit)
models_export={}
for lang in ('LA','EN'):
 for kind in ('uniform','unigram','bigram'):
  a,b=odds(fit[lang],kind);models_export[lang+'_'+kind]=dict(start=serialize(a),transition={x+y:serialize(b[x,y]) for x in LETTERS for y in LETTERS})
dump(O/'context_weights.json',models_export)
dump(O/'models_frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),before_message_selection=True,roles_sha256=sha(O/'roles_frozen.json'),hashes={p.as_posix():sha(p) for p in [O/'context_counts.json',O/'context_weights.json',O/'context_fit_LA.jsonl.gz',O/'context_fit_EN.jsonl.gz']},prior_exposed_FIT_only=True,no_native_CAL_FINAL=True))
messages=[];visited=[];shortages=[]
for lang in ('LA','EN'):
 selected=roles[lang]['selected_probe_groups'];number=Counter();bygroup={g:[] for g in selected}
 for p in readgz(f'results/E087/v1/{lang}/paragraph_spans.jsonl.gz'):
  if p['group'] not in bygroup or number[p['group']]>=3:continue
  text,ids=paragraph(p);eligible=len(text)>=120;visited.append(dict(language=lang,group=p['group'],paragraph_id=p['paragraph_id'],normalized_characters=len(text),eligible_length=eligible))
  if not eligible:continue
  i=number[p['group']];mid=lang+'|'+p['group']+'|'+p['paragraph_id']+'|'+str(i);truth=text[:120];number[p['group']]+=1
  messages.append(dict(message_id=mid,language=lang,group=p['group'],paragraph_id=p['paragraph_id'],eligible_span_ids=ids,normalized_source_sha256=sha256(text.encode()).hexdigest(),prefix_start=0,prefix_end=120,truth=truth,kind='natural'))
  chars=list(truth);random.Random(seed('E212_shuffled|'+mid)).shuffle(chars);shuffled=''.join(chars);assert Counter(shuffled)==Counter(truth)
  messages.append(dict(message_id=mid,language=lang,group=p['group'],paragraph_id=p['paragraph_id'],eligible_span_ids=ids,normalized_source_sha256=sha256(text.encode()).hexdigest(),prefix_start=0,prefix_end=120,truth=shuffled,kind='shuffled',natural_truth_sha256=sha256(truth.encode()).hexdigest()))
 for g in selected:shortages.append(dict(language=lang,group=g,messages=number[g],shortage=3-number[g]))
 assert number.total()>0
savegz(O/'messages.jsonl.gz',messages);savegz(O/'visited_probe_paragraphs.jsonl.gz',visited);dump(O/'probe_shortages.json',shortages)
dump(O/'exposure.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),original_roles='E087 FIT only',subroles=roles,native_CAL_FINAL_SeedLing_closed=True,published_book16_excluded=True,prior_exposed_probes_not_fresh_heldout=True,selected_messages=len(messages),visited_probe_paragraphs=len(visited),models_frozen_before_selection_sha256=sha(O/'models_frozen.json')))
same_files=('context_counts.json','context_weights.json','context_fit_LA.jsonl.gz','context_fit_EN.jsonl.gz','roles_frozen.json','messages.jsonl.gz','visited_probe_paragraphs.jsonl.gz','probe_shortages.json')
for name in same_files:assert sha(O/name)==sha(Path('results/E212/v1')/name),name
dump(O/'original_setup_reproduction.json',dict(status='pass',all_eight_setup_artifacts_bit_exact=True,files={name:sha(O/name) for name in same_files},before_original_encoder_outcomes=True,original_setup_failure_retained=True))
u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf-8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf-8').splitlines()];books,_,_=source_books(u,b);table=load('results/E201/v1/table_rows.json')
cache={}
for version in ('v1','v2'):
 for lang in ('LA','EN'):
  for arm in ('UNIFORM','MATCHING_UNIGRAM','MATCHING_BIGRAM','OTHER_LANGUAGE_BIGRAM'):
   other='EN' if lang=='LA' else 'LA';source=other if arm=='OTHER_LANGUAGE_BIGRAM' else lang;kind='uniform' if arm=='UNIFORM' else 'unigram' if arm=='MATCHING_UNIGRAM' else 'bigram'
   cache[version,lang,arm]=ContextReadingGraph(books[version],*odds(fit[source],kind))
(O/'units').mkdir();(O/'encoders').mkdir();outputs=[];unit=0
for mi,msg in enumerate(messages):
 for version in ('v1','v2'):
  identity=version+'|'+msg['message_id']+'|'+msg['kind'];rng=TracedRandom(seed('E212_encrypt|'+identity));e=env(version,rng,table);assert e['clean_line'](msg['truth'])==msg['truth']
  encrypted=e['encrypt_naibbe'](msg['truth'],e['generate_placeholder_tables'](),e['placeholder_to_glyph'],use_78=e['USE_78_CARD_DECK'],pre_plaintext_file=None)
  space_rng=TracedRandom(seed('E212_space|'+identity));e['random']=space_rng
  zero=e['respace_line'](' '.join(encrypted),0.);loss=e['respace_line'](' '.join(encrypted),.03)
  record=dict(message_index=mi,message_id=msg['message_id'],kind=msg['kind'],version=version,default_deck_cards=sum(e['CARD_WEIGHTS'][e['USE_78_CARD_DECK']].values()),encrypted_tokens=encrypted,rate0=zero,rate003=loss,encryption_random_trace=rng.trace,separator_random_trace=space_rng.trace,ambiguity_retries=e['ambiguity_retries'],selected_original_AST_only=True)
  dump(O/f'encoders/{mi:03d}_{version}.json',record)
  for rate,cipher in [('0',zero),('0.03',loss)]:
   local=[];tokens=cipher.split(' ')
   for arm in ('UNIFORM','MATCHING_UNIGRAM','MATCHING_BIGRAM','OTHER_LANGUAGE_BIGRAM'):
    graph=cache[version,msg['language'],arm];result=graph.parse(tokens);edges,n=graph.edges(tokens);truth_mass=graph.stream_mass(edges,n,msg['truth']);pred=result['selected_plaintext'];prediction=pred if pred is not None else ''
    row=dict(unit=unit,message_index=mi,message_id=msg['message_id'],language=msg['language'],group=msg['group'],kind=msg['kind'],version=version,rate=rate,arm=arm,result=serialize(result),known_truth_weight=serialize(truth_mass),known_truth_conditional_mass=serialize(truth_mass/result['total_weight']) if result['paths'] else None,target_length=120,decoded_length=len(prediction),edit_errors=exact_distance(msg['truth'],prediction),exact=pred==msg['truth'],unknown=pred is None,known_truth_retained=truth_mass>0)
    local.append(row);outputs.append(row)
   dump(O/f'units/{unit:04d}.json',local);unit+=1
   if unit%8==0:dump(O/'progress.json',dict(units=unit,outputs=len(outputs),seconds=time.perf_counter()-start));print(load(O/'progress.json'),flush=True)
   if time.perf_counter()-start>=3600:
    dump(O/'incomplete.json',dict(stage='decoding',completed_units=unit,completed_outputs=len(outputs),reason='fixed3600secondcap',gates_not_scored=True));sys.exit(2)
strata=[]
for lang in ('LA','EN'):
 for version in ('v1','v2'):
  for rate in ('0','0.03'):
   for kind in ('natural','shuffled'):
    for arm in ('UNIFORM','MATCHING_UNIGRAM','MATCHING_BIGRAM','OTHER_LANGUAGE_BIGRAM'):
     rr=[z for z in outputs if (z['language'],z['version'],z['rate'],z['kind'],z['arm'])==(lang,version,rate,kind,arm)];n=len(rr)
     assert n
     strata.append(dict(language=lang,version=version,rate=rate,kind=kind,arm=arm,messages=n,target_characters=120*n,edit_errors=sum(z['edit_errors'] for z in rr),CER=sum(z['edit_errors'] for z in rr)/(120*n),exact_messages=sum(z['exact'] for z in rr),unknown_messages=sum(z['unknown'] for z in rr),known_truth_missing=sum(not z['known_truth_retained'] for z in rr),decoded_characters=sum(z['decoded_length'] for z in rr),best_tied_streams=sum(not z['result']['unique_best_plaintext'] for z in rr),structurally_unique_graphs=sum(z['result']['paths']==1 for z in rr)))
def get(lang,v,arm):return next(z for z in strata if (z['language'],z['version'],z['rate'],z['kind'],z['arm'])==(lang,v,'0.03','natural',arm))
gates=dict(context_below_unigram_each_source_version=all(get(l,v,'MATCHING_BIGRAM')['CER']<get(l,v,'MATCHING_UNIGRAM')['CER'] for l in ('LA','EN') for v in ('v1','v2')),matching_below_other_each_source_version=all(get(l,v,'MATCHING_BIGRAM')['CER']<get(l,v,'OTHER_LANGUAGE_BIGRAM')['CER'] for l in ('LA','EN') for v in ('v1','v2')),ten_percent_each_source_version=all(get(l,v,'MATCHING_BIGRAM')['CER']<=.1 for l in ('LA','EN') for v in ('v1','v2')),all_original_truth_retained=all(z['known_truth_retained'] for z in outputs))
dump(O/'strata.json',strata);dump(O/'summary.json',dict(gates=gates,joint_context_qualification=all(gates.values()),messages=len(messages),natural_messages=sum(z['kind']=='natural' for z in messages),encoder_runs=2*len(messages),units=unit,outputs=len(outputs),strata=64,prior_exposed_FIT_only=True,known_key_supplied=True,score_not_original_encoder_likelihood=True,not_translation_or_unknown_language_acceptance=True,seconds=time.perf_counter()-start))
print(load(O/'summary.json'),flush=True)
