from pathlib import Path
from fractions import Fraction as F
from hashlib import sha256
from collections import Counter,defaultdict
from itertools import combinations
from math import factorial
import sys,json,time,random,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.exact_bigram_key import ExactBigramKey,count_streams
O=Path('results/E218/v1');reg=load('data/metadata/E218_preregistration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
assert sha(reg['protocol'])==reg['sha256'] and not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_bigram_key','tests.test_E218_hidden_key_interface'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 28 tests' in q.stderr
messages=readgz('results/E212/v2/messages.jsonl.gz');selected=[];counts=Counter()
for i,z in enumerate(messages):
 if z['kind']=='natural' and counts[z['language']]<4:selected.append(i);counts[z['language']]+=1
ids={messages[i]['message_id'] for i in selected};canonical=defaultdict(set)
for line in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf-8').splitlines():
 z=json.loads(line)
 if z['active']:canonical[z['ciphertext']].add(z['plaintext'])
for line in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf-8').splitlines():
 z=json.loads(line)
 if z['active'] and z['v2_safe']:canonical[z['ciphertext']].add(z['plaintext'])
fit=load('results/E212/v2/context_counts.json');letters=sorted(fit['LA']['unigrams']);assert letters==load(O/'letters.json') and len(letters)==23;rank={c:i for i,c in enumerate(letters)}
def seed(s):return int(sha256(s.encode()).hexdigest(),16)
requests=[];ledger=[]
for i,m in enumerate(messages):
 if m['message_id'] not in ids:continue
 unit=4*i+2;old=load(f'results/E212/v2/units/{unit:04d}.json')[0];parts=[canonical[t] for t in old['result']['tokens']];assert all(len(p)==1 for p in parts);literal=''.join(next(iter(p)) for p in parts);assert literal==m['truth']
 rid=sha256(('E218_request|'+m['message_id']+'|'+m['kind']).encode()).hexdigest()[:24];perm=list(range(23));random.Random(seed('E218_hidden|'+rid)).shuffle(perm);key=[None]*23
 for a,b in enumerate(perm):key[b]=a
 symbols=[perm[rank[c]] for c in literal];requests.append(dict(request_id=rid,language=m['language'],symbols=symbols));observed=sorted(set(symbols));ledger.append(dict(request_id=rid,message_index=i,message_id=m['message_id'],language=m['language'],kind=m['kind'],source_unit=unit,literal_truth=literal,truth_key=key,plaintext_to_symbol=perm,observed_symbols=observed,unused_symbols=sorted(set(range(23))-set(observed)),original_tokens=old['result']['tokens'],source_normalization='frozen E212 canonical23/120characters',known_structure='v2 ordinary token one/twoletter mapping supplied before opaque relabeling',role='AUDIT_ONLY_NOT_SOLVER_INPUT'))
assert requests==load(O/'requests.json') and ledger==load(O/'audit_only_truth.json') and len(requests)==16
weights={}
for lang in ('LA','EN'):
 c=fit[lang];u=c['unigrams'];p=c['pairs'];N=sum(u.values());a=[F(23*(u[x]+1),N+23) for x in letters];b=[[F(23*(p[x+y]+1),sum(p[x+k] for k in letters)+23) for y in letters] for x in letters];weights[lang]=(a,b)
 export=load('results/E212/v2/context_weights.json')[lang+'_bigram'];assert [serialize(v) for v in a]==[export['start'][x] for x in letters] and [[serialize(v) for v in row] for row in b]==[[export['transition'][x+y] for y in letters] for x in letters]
def literal_score(symbols,key,a,b):
 text=[key[i] for i in symbols];score=a[text[0]]
 for x,y in zip(text,text[1:]):score*=b[x][y]
 return score
rows=[];starts_checked=0;trajectories=0;neighbors=0;proposals=0;begin=time.perf_counter()
for i,(request,truth) in enumerate(zip(requests,ledger)):
 rid=request['request_id'];symbols=request['symbols'];freq=Counter(symbols);left=sorted(range(23),key=lambda k:(-freq[k],k));right=sorted(range(23),key=lambda k:(-fit[request['language']]['unigrams'][letters[k]],k));key=[None]*23
 for x,y in zip(left,right):key[x]=y
 starts=[key]
 for n in range(1,4):
  k=list(range(23));random.Random(seed('E218_start|'+rid+'|'+str(n))).shuffle(k);starts.append(k)
 for arm in ('MATCHING','OTHER_LANGUAGE'):
  lang=request['language'] if arm=='MATCHING' else 'EN' if request['language']=='LA' else 'LA';a,b=weights[lang];saved=load(O/f'searches/{i:02d}_{arm}.json');result=saved['result'];assert saved['request_index']==i and saved['arm']==arm and result['initial_keys']==starts
  kernel=ExactBigramKey(count_streams([symbols],23),a,b);replays=[kernel.search(k,100) for k in starts];assert serialize(replays)==result['restarts'];starts_checked+=4
  for replay in replays:
   previous=None;visited=set()
   for j,t in enumerate(replay['trajectory']):
    k=tuple(t['key']);assert k not in visited;visited.add(k);score=literal_score(symbols,k,a,b)
    if previous is not None:assert score>previous and score/previous==t['ratio']
    else:assert t['ratio']==1 and t['pair']is None
    previous=score;trajectories+=1
   assert previous==replay['score'];endpoint=tuple(replay['key']);improving=0
   for x,y in combinations(range(23),2):
    candidate=list(endpoint);candidate[x],candidate[y]=candidate[y],candidate[x];improving+=literal_score(symbols,candidate,a,b)>previous;neighbors+=1
   assert replay['converged']==(improving==0)
  best=max(t['score'] for t in replays);chosen=min((j for j,t in enumerate(replays) if t['score']==best),key=lambda j:(tuple(replays[j]['key']),j));key=replays[chosen]['key'];assert (result['chosen_restart'],result['selected_key'],result['selected_score'])==(chosen,key,serialize(best))
  pc=sum(len(t['trajectory'])*253 for t in replays);assert result['proposal_evaluations']==pc;proposals+=pc;assert result['all_restarts_converged']==all(t['converged'] for t in replays)
  decoded=''.join(letters[key[v]] for v in symbols);correct=sum(x==y for x,y in zip(decoded,truth['literal_truth']));n=len(symbols);present=truth['observed_symbols'];Kcorrect=sum(key[v]==truth['truth_key'][v] for v in present);true_score=literal_score(symbols,truth['truth_key'],a,b);observed_correct=decoded==truth['literal_truth'];category='observed_correct' if observed_correct else 'wrong_selected_above_truth' if best>true_score else 'truth_above_selected' if true_score>best else 'wrong_tied_with_truth'
  if observed_correct:assert best==true_score and Kcorrect==len(present)
  rows.append(dict(request_index=i,request_id=rid,language=request['language'],kind=truth['kind'],arm=arm,target_characters=n,correct_characters=correct,character_agreement=correct/n,observed_symbols=len(present),correct_observed_assignments=Kcorrect,observed_key_agreement=Kcorrect/len(present),unused_symbols=len(truth['unused_symbols']),indistinguishable_unused_completions=factorial(len(truth['unused_symbols'])),exact_message=observed_correct,all_restarts_converged=result['all_restarts_converged'],decoded=decoded,selected_key=key,selected_score=serialize(best),truth_score=serialize(true_score),objective_certificate=category,proposal_evaluations=pc))
  dump(O/'audit_progress.json',dict(completed_arms=len(rows),restart_trajectories_checked=trajectories,endpoint_neighbors_checked=neighbors,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
  if time.perf_counter()-begin>3600:dump(O/'audit_incomplete.json',dict(completed_arms=len(rows),metrics_not_scored=True));sys.exit(2)
assert len(rows)==32 and starts_checked==128 and neighbors==32384
stats=[]
for lang in ('LA','EN'):
 for kind in ('natural','shuffled'):
  for arm in ('MATCHING','OTHER_LANGUAGE'):
   rr=[z for z in rows if(z['language'],z['kind'],z['arm'])==(lang,kind,arm)];n=len(rr);N=sum(z['target_characters'] for z in rr);C=sum(z['correct_characters'] for z in rr);stats.append(dict(language=lang,kind=kind,arm=arm,messages=n,target_characters=N,correct_characters=C,character_agreement=C/N,exact_messages=sum(z['exact_message'] for z in rr),mean_observed_key_agreement=sum(z['observed_key_agreement'] for z in rr)/n,all_converged=all(z['all_restarts_converged'] for z in rr),objective_categories=dict(sorted(Counter(z['objective_certificate'] for z in rr).items()))))
def get(l,a):return next(z for z in stats if(z['language'],z['kind'],z['arm'])==(l,'natural',a))
gates=dict(matching_ninety_percent_each=all(get(l,'MATCHING')['character_agreement']>=.9 for l in ('LA','EN')),matching_above_other_each=all(get(l,'MATCHING')['character_agreement']>get(l,'OTHER_LANGUAGE')['character_agreement'] for l in ('LA','EN')),one_exact_each=all(get(l,'MATCHING')['exact_messages']>=1 for l in ('LA','EN')),all_restarts_converged=all(z['all_restarts_converged'] for z in rows))
dump(O/'recovery_rows.json',rows);dump(O/'strata.json',stats);dump(O/'summary.json',dict(gates=gates,joint_source_key_gate=all(gates.values()),requests=16,natural_messages=8,shuffled_messages=8,arm_results=32,restarts=128,proposal_evaluations=proposals,objective_categories=dict(Counter(z['objective_certificate'] for z in rows)),supplied_family_structure_and_language=True,prior_exposed_FIT=True,not_native_or_unknown_language_decipherment=True));prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=28,requests_truth_starts_models_exact=True,complete_proposal_replay_shared_qualified_kernel=True,restarts_exact=128,independent_literal_trajectory_scores=trajectories,independent_literal_endpoint_neighbors=neighbors,metrics_and_gates_independent=True,solver_request_interface_excludes_truth=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'),flush=True)