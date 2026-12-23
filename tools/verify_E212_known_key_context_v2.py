"""E212 source/count/trajectory audit; shared E211 decoder disclosed, math independently qualified there."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256 as H
from datetime import datetime,timezone
import sys,gzip,json,random,subprocess,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from src.statistics.naibbe_source_paths import encoder_env
from src.statistics.context_reading_graph import ContextReadingGraph
from tools.run_E211_context_graph import serialize
O=Path('results/E212/v2');r=load('data/metadata/E212_preregistration_v2.json')
assert not (O/'validation.json').exists() and not (O/'incomplete.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
assert sha(r['protocol'])==r['sha256']
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E212_context_helpers','tests.test_context_reading_graph','tests.test_E212_version_configuration_v2'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 44 tests' in q.stderr
letters='abcdefghilmnopqrstuvxyz';assert len(letters)==23
groups=load('results/E087/v1/groups.json');roles=load(O/'roles_frozen.json');expected_roles={}
for lang in ('LA','EN'):
 ids=[z['group'] for z in groups if z['language']==lang and z['usage']=='fit' and not(lang=='LA' and z['group']=='16')]
 ids.sort(key=lambda g:(H(('E212|'+lang+'|'+g).encode()).hexdigest(),g));n=3*len(ids)//4
 expected_roles[lang]=dict(language=lang,context_fit=ids[:n],message_probe=ids[n:],selected_probe_groups=ids[n:n+12],excluded_public_group='16' if lang=='LA' else None)
assert roles==expected_roles and sha(O/'roles_frozen.json')==r['roles_frozen_sha256']
def text(row):
 ss=[s for s in row['spans'] if s.get('kind')=='word' and s.get('eligible')]
 t=''.join(s['target'] for s in ss);assert not set(t)-set('abcdefghijklmnopqrstuvwxyz')
 return t.replace('w','uu').replace('j','i').replace('k','c'),[s['token_id'] for s in ss]
counts={};frozen=load(O/'models_frozen.json');assert frozen['before_message_selection'] and frozen['roles_sha256']==sha(O/'roles_frozen.json')
for p,h in frozen['hashes'].items():assert sha(p)==h
messages=[];visits=[];shortages=[]
for lang in ('LA','EN'):
 paragraphs=readgz(f'results/E087/v1/{lang}/paragraph_spans.jsonl.gz');remaining=100000;used=[];rows=[]
 for p in paragraphs:
  assert p['usage']=='fit'
  if p['group'] not in roles[lang]['context_fit']:continue
  s,ids=text(p)
  if not s:continue
  take=s[:remaining];used.append(take);rows.append(dict(language=lang,group=p['group'],paragraph_id=p['paragraph_id'],source_paragraph_stream_sha256=H(s.encode()).hexdigest(),eligible_span_ids=ids,used_characters=len(take),source_characters=len(s),truncated=len(take)<len(s)));remaining-=len(take)
  if not remaining:break
 assert remaining==0 and readgz(O/f'context_fit_{lang}.jsonl.gz')==rows
 u={c:0 for c in letters};b={a+c:0 for a in letters for c in letters}
 for s in used:
  for c in s:u[c]+=1
  for j in range(1,len(s)):b[s[j-1:j+1]]+=1
 counts[lang]=dict(total=sum(u.values()),unigrams=u,pairs=b,paragraphs=len(used))
 n=Counter();chosen=roles[lang]['selected_probe_groups']
 for p in paragraphs:
  if p['group'] not in chosen or n[p['group']]>=3:continue
  s,ids=text(p);visits.append(dict(language=lang,group=p['group'],paragraph_id=p['paragraph_id'],normalized_characters=len(s),eligible_length=len(s)>=120))
  if len(s)<120:continue
  mid=lang+'|'+p['group']+'|'+p['paragraph_id']+'|'+str(n[p['group']]);n[p['group']]+=1;truth=s[:120]
  base=dict(message_id=mid,language=lang,group=p['group'],paragraph_id=p['paragraph_id'],eligible_span_ids=ids,normalized_source_sha256=H(s.encode()).hexdigest(),prefix_start=0,prefix_end=120)
  messages.append(dict(**base,truth=truth,kind='natural'));chars=list(truth);random.Random(int(H(('E212_shuffled|'+mid).encode()).hexdigest(),16)).shuffle(chars);assert Counter(chars)==Counter(truth)
  messages.append(dict(**base,truth=''.join(chars),kind='shuffled',natural_truth_sha256=H(truth.encode()).hexdigest()))
 for g in chosen:shortages.append(dict(language=lang,group=g,messages=n[g],shortage=3-n[g]))
assert counts==load(O/'context_counts.json') and messages==readgz(O/'messages.jsonl.gz') and visits==readgz(O/'visited_probe_paragraphs.jsonl.gz') and shortages==load(O/'probe_shortages.json')
weights=load(O/'context_weights.json');all_weights={}
for lang,c in counts.items():
 for kind in ('uniform','unigram','bigram'):
  N=c['total'];u=c['unigrams'];b=c['pairs'];start={a:F(1) if kind=='uniform' else F(23*(u[a]+1),N+23) for a in letters};transition={}
  for a in letters:
   row_total=sum(b[a+d] for d in letters)
   for d in letters:transition[a,d]=F(1) if kind=='uniform' else start[d] if kind=='unigram' else F(23*(b[a+d]+1),row_total+23)
  assert sum(start.values())==23 and all(sum(transition[a,d] for d in letters)==23 for a in letters)
  assert weights[lang+'_'+kind]==dict(start=serialize(start),transition={a+d:serialize(transition[a,d]) for a in letters for d in letters})
  all_weights[lang,kind]=start,transition

reproduction=load(O/'original_setup_reproduction.json');assert reproduction['status']=='pass' and reproduction['before_original_encoder_outcomes']
for name,h in reproduction['files'].items():assert sha(O/name)==h==sha(Path('results/E212/v1')/name)
assert len(reproduction['files'])==8 and load('results/E212/v1/setup_failure_v1.json')['no_encoder_or_decoder_outcomes']
tables=load('results/E201/v1/table_rows.json');unigrams=[json.loads(s) for s in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf-8').splitlines()];bigrams=[json.loads(s) for s in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf-8').splitlines()]
sets={v:defaultdict(set) for v in ('v1','v2')}
for z in unigrams:
 if z['active']:
  for v in sets:sets[v][z['ciphertext']].add(z['plaintext'])
for z in bigrams:
 if not z['active']:continue
 if z['v1_accepted']:sets['v1'][z['ciphertext']].add(z['plaintext'])
 if z['v2_safe']:sets['v2'][z['ciphertext']].add(z['plaintext'])
books={v:{k:sorted(p) for k,p in values.items()} for v,values in sets.items()}
class AuditRandom:
 def __init__(self,s):self.random_state=random.Random(int(H(s.encode()).hexdigest(),16));self.trace=[]
 def random(self):
  x=self.random_state.random();self.trace.append({'operation':'random','value':x});return x
 def shuffle(self,x):
  prior=x.copy();self.random_state.shuffle(x);self.trace.append({'operation':'shuffle','before':prior,'after':x.copy()})
cache={}
for v in ('v1','v2'):
 for lang in ('LA','EN'):
  for arm in ('UNIFORM','MATCHING_UNIGRAM','MATCHING_BIGRAM','OTHER_LANGUAGE_BIGRAM'):
   l=('EN' if lang=='LA' else 'LA') if arm=='OTHER_LANGUAGE_BIGRAM' else lang;k='uniform' if arm=='UNIFORM' else 'unigram' if arm=='MATCHING_UNIGRAM' else 'bigram'
   cache[v,lang,arm]=ContextReadingGraph(books[v],*all_weights[l,k])
def distance(a,b):
 matrix=[[0]*(len(b)+1) for _ in range(len(a)+1)]
 for i in range(len(a)+1):matrix[i][0]=i
 for j in range(len(b)+1):matrix[0][j]=j
 for i in range(1,len(a)+1):
  for j in range(1,len(b)+1):matrix[i][j]=min(matrix[i-1][j]+1,matrix[i][j-1]+1,matrix[i-1][j-1]+int(a[i-1]!=b[j-1]))
 return matrix[-1][-1]
outputs=[];unit=0;start_time=time.perf_counter();source_runs=0;trace_entries=0
for mi,msg in enumerate(messages):
 for v in ('v1','v2'):
  identity=v+'|'+msg['message_id']+'|'+msg['kind'];rng=AuditRandom('E212_encrypt|'+identity)
  file='06_naibbe.py' if v=='v1' else '07_naibbe_v2.py';e=encoder_env('data/raw/LR007_naibbe/v2_sources/'+file,rng)
  assert (e['RESPACING'],e['UNAMBIGUOUS'],e['USE_78_CARD_DECK'],e['SPACE_REMOVAL_RATE'])==(17,True,v=='v2',.03)
  assert e['MAX_BIGRAM_RETRIES']==10000 if v=='v2' else 'MAX_BIGRAM_RETRIES' not in e
  mapping={z['code']:z['glyphs'] for z in tables};e['placeholder_to_glyph']=mapping;e['unigram_glyphs']={z['glyphs'] for z in tables if z['code'].startswith('unigram_')}
  if v=='v2':e['bigram_catalog']=e['build_bigram_catalog'](e['ALPHABET'],e['TABLES'],mapping)
  assert e['clean_line'](msg['truth'])==msg['truth']
  encrypted=e['encrypt_naibbe'](msg['truth'],e['generate_placeholder_tables'](),mapping,use_78=e['USE_78_CARD_DECK'],pre_plaintext_file=None)
  sp=AuditRandom('E212_space|'+identity);e['random']=sp;zero=e['respace_line'](' '.join(encrypted),0.);loss=e['respace_line'](' '.join(encrypted),.03)
  expected=dict(message_index=mi,message_id=msg['message_id'],kind=msg['kind'],version=v,default_deck_cards=sum(e['CARD_WEIGHTS'][e['USE_78_CARD_DECK']].values()),encrypted_tokens=encrypted,rate0=zero,rate003=loss,encryption_random_trace=rng.trace,separator_random_trace=sp.trace,ambiguity_retries=e['ambiguity_retries'],selected_original_AST_only=True)
  assert load(O/f'encoders/{mi:03d}_{v}.json')==expected;source_runs+=1;trace_entries+=len(rng.trace)+len(sp.trace)
  for rate,cipher in [('0',zero),('0.03',loss)]:
   saved=load(O/f'units/{unit:04d}.json');assert len(saved)==4
   for row,arm in zip(saved,('UNIFORM','MATCHING_UNIGRAM','MATCHING_BIGRAM','OTHER_LANGUAGE_BIGRAM')):
    graph=cache[v,msg['language'],arm];result=graph.parse(cipher.split(' '));edges,n=graph.edges(cipher.split(' '));known=graph.stream_mass(edges,n,msg['truth']);pred=result['selected_plaintext'];s=pred if pred is not None else ''
    expected=dict(unit=unit,message_index=mi,message_id=msg['message_id'],language=msg['language'],group=msg['group'],kind=msg['kind'],version=v,rate=rate,arm=arm,result=serialize(result),known_truth_weight=serialize(known),known_truth_conditional_mass=serialize(known/result['total_weight']) if result['paths'] else None,target_length=120,decoded_length=len(s),edit_errors=distance(msg['truth'],s),exact=pred==msg['truth'],unknown=pred is None,known_truth_retained=known>0)
    assert row==expected,(unit,arm);outputs.append(expected)
   unit+=1
   if unit%8==0:dump(O/'audit_progress.json',dict(units=unit,outputs=len(outputs),seconds=time.perf_counter()-start_time));print(load(O/'audit_progress.json'),flush=True)
   if time.perf_counter()-start_time>=3600:dump(O/'audit_incomplete.json',dict(completed_units=unit,reason='fixed3600secondcap',noPASS=True));sys.exit(2)
assert len(list((O/'units').glob('*.json')))==unit and len(list((O/'encoders').glob('*.json')))==source_runs
strata=[]
for lang in ('LA','EN'):
 for v in ('v1','v2'):
  for rate in ('0','0.03'):
   for kind in ('natural','shuffled'):
    for arm in ('UNIFORM','MATCHING_UNIGRAM','MATCHING_BIGRAM','OTHER_LANGUAGE_BIGRAM'):
     xs=[x for x in outputs if (x['language'],x['version'],x['rate'],x['kind'],x['arm'])==(lang,v,rate,kind,arm)];N=len(xs);E=sum(x['edit_errors'] for x in xs);assert N
     strata.append(dict(language=lang,version=v,rate=rate,kind=kind,arm=arm,messages=N,target_characters=120*N,edit_errors=E,CER=E/(120*N),exact_messages=sum(x['exact'] for x in xs),unknown_messages=sum(x['unknown'] for x in xs),known_truth_missing=sum(not x['known_truth_retained'] for x in xs),decoded_characters=sum(x['decoded_length'] for x in xs),best_tied_streams=sum(not x['result']['unique_best_plaintext'] for x in xs),structurally_unique_graphs=sum(x['result']['paths']==1 for x in xs)))
assert load(O/'strata.json')==strata
def get(l,v,a):return next(z for z in strata if (z['language'],z['version'],z['rate'],z['kind'],z['arm'])==(l,v,'0.03','natural',a))
gates=dict(context_below_unigram_each_source_version=all(get(l,v,'MATCHING_BIGRAM')['CER']<get(l,v,'MATCHING_UNIGRAM')['CER'] for l in ('LA','EN') for v in ('v1','v2')),matching_below_other_each_source_version=all(get(l,v,'MATCHING_BIGRAM')['CER']<get(l,v,'OTHER_LANGUAGE_BIGRAM')['CER'] for l in ('LA','EN') for v in ('v1','v2')),ten_percent_each_source_version=all(get(l,v,'MATCHING_BIGRAM')['CER']<=.1 for l in ('LA','EN') for v in ('v1','v2')),all_original_truth_retained=all(z['known_truth_retained'] for z in outputs))
s=load(O/'summary.json');assert s['gates']==gates and s['joint_context_qualification']==all(gates.values()) and (s['messages'],s['natural_messages'],s['encoder_runs'],s['units'],s['outputs'],s['strata'])==(len(messages),len(messages)//2,source_runs,unit,len(outputs),64)
prior=prior_checks();g=load('logs/storage_resume_2026_10_03/E212_known_key_context_v2_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=44,ID_roles_sourceprefixes_normalization_counts_weights_exact=True,messages=len(messages),original_encoder_replays=source_runs,RNG_trace_entries_exact=trace_entries,outputs_all_fields_exact=len(outputs),strata_exact=64,gates_exact=True,shared_qualified_E211_graph_arithmetic=True,shared_qualified_AST_source_extraction=True,independent_model_counts_and_weights_and_random_stream_and_distance=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start_time))
print(load(O/'validation.json'),flush=True)
