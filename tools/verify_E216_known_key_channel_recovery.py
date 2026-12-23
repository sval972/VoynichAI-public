from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
import sys,json,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.run_E211_context_graph import serialize
from src.statistics.component_channel_graph import ComponentChannelGraph
from src.statistics.stream_mass_certificates import classify
O=Path('results/E216/v1');reg=load('data/metadata/E216_preregistration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
assert sha(reg['protocol'])==reg['sha256'] and not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_component_channel_graph','tests.test_stream_mass_certificates'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 33 tests' in q.stderr
bks={v:defaultdict(set) for v in ('v1','v2')}
for line in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf-8').splitlines():
 z=json.loads(line)
 if z['active']:
  for v in bks:bks[v][z['ciphertext']].add(z['plaintext'])
for line in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf-8').splitlines():
 z=json.loads(line)
 if z['active']:
  for v,flag in [('v1','v1_accepted'),('v2','v2_safe')]:
   if z[flag]:bks[v][z['ciphertext']].add(z['plaintext'])
bks={v:{k:sorted(vs) for k,vs in sorted(b.items())} for v,b in bks.items()};counts=load('results/E212/v2/context_counts.json');alphabet=sorted(counts['LA']['unigrams']);new={};disabled={}
for v in ('v1','v2'):
 for language in ('LA','EN'):
  for arm in ('UNIFORM','MATCHING_UNIGRAM','MATCHING_BIGRAM','OTHER_LANGUAGE_BIGRAM'):
   lang=('EN' if language=='LA' else 'LA') if arm=='OTHER_LANGUAGE_BIGRAM' else language;c=counts[lang];u=c['unigrams'];p=c['pairs'];N=sum(u.values());kind=0 if arm=='UNIFORM' else 1 if arm=='MATCHING_UNIGRAM' else 2
   a={x:F(1) if kind==0 else F(23*(u[x]+1),N+23) for x in alphabet};b={(x,y):F(1) if kind==0 else a[y] if kind==1 else F(23*(p[x+y]+1),sum(p[x+k] for k in alphabet)+23) for x in alphabet for y in alphabet}
   disabled[v,language,arm]=ComponentChannelGraph(bks[v],a,b,F(3,100),enabled=False)
   for rate in ('0','0.03'):new[v,language,arm,rate]=ComponentChannelGraph(bks[v],a,b,F(0) if rate=='0' else F(3,100))

def distance(a,b):
 d=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  z=[i]
  for j,y in enumerate(b,1):z.append(min(d[j]+1,z[j-1]+1,d[j-1]+int(x!=y)))
  d=z
 return d[-1]

match_cache={};literal_by={v:defaultdict(list) for v in bks}
for v,book in bks.items():
 for glyph,values in book.items():literal_by[v][glyph[0]].append((glyph,values))
def literal_matches(v,token):
 key=(v,token)
 if key not in match_cache:
  match_cache[key]=[[(i+len(g),plain) for g,ps in literal_by[v][token[i]] if token.startswith(g,i) for plain in ps] for i in range(len(token))]
 return match_cache[key]

def forward_oracle(v,tokens,start,transition,rate,truth):
 nodes=[[] for _ in range(sum(len(t)+1 for t in tokens)+1)];n=len(nodes)-1;off=0
 for ti,t in enumerate(tokens):
  end=off+len(t)
  for i,values in enumerate(literal_matches(v,t)):
   for target,plain in values:
    dest=off+target;f=(F(1) if dest==n-1 else F(17,36)) if len(plain)==1 else F(19,36)
    if dest<end:f*=rate
    if f:nodes[off+i].append((dest,plain,f))
  if ti==len(tokens)-1 or rate!=1:nodes[end].append((end+1,'',F(1) if ti==len(tokens)-1 else 1-rate))
  off=end+1
 def edge(previous,plain,f):
  for letter in plain:f*=start[letter] if previous is None else transition[previous,letter];previous=letter
  return previous,f
 states=[{} for _ in nodes];states[0][None]=(1,F(1),F(1),1)
 for i in range(n):
  for previous,(count,mass,best,bc) in states[i].items():
   for dest,plain,f in nodes[i]:
    last,w=edge(previous,plain,f);candidate=best*w;c,m,b,k=states[dest].get(last,(0,F(0),None,0));newbest=candidate if b is None else max(b,candidate);newk=bc if b is None or candidate>b else k+bc if candidate==b else k;states[dest][last]=(c+count,m+mass*w,newbest,newk)
 final=states[n];count=sum(z[0] for z in final.values());total=sum((z[1] for z in final.values()),F(0));best=max((z[2] for z in final.values()),default=None);bc=sum(z[3] for z in final.values() if z[2]==best)
 intersection=[{} for _ in nodes];intersection[0][0]=F(1)
 for i in range(n):
  for j,mass in intersection[i].items():
   previous=truth[j-1] if j else None
   for dest,plain,f in nodes[i]:
    if truth.startswith(plain,j) and j+len(plain)<=len(truth):
     last,w=edge(previous,plain,f);k=j+len(plain);intersection[dest][k]=intersection[dest].get(k,F(0))+mass*w
 return count,total,best,bc,intersection[n].get(len(truth),F(0))

messages=readgz('results/E212/v2/messages.jsonl.gz');rows=[];seen=set();forward=[];begin=time.perf_counter();baseline=0
for file in sorted(Path('results/E212/v2/units').glob('*.json')):
 expected=[]
 for old in load(file):
  key=(old['version'],old['language'],old['arm'],old['rate']);graph=new[key];tokens=old['result']['tokens'];r=graph.parse(tokens);edges,n=graph.edges(tokens);truth=messages[old['message_index']]['truth'];known=graph.stream_mass(edges,n,truth);pred=r['selected_plaintext'];plain='' if pred is None else pred;cert=classify(r['total_weight'],known,r['selected_stream_weight'],r['best_path_weight'],pred==truth) if known>0 and r['paths'] else dict(category='truth_missing',truth_unique_mass_maximizer_certified=False)
  zz={x:old[x] for x in ('unit','message_index','message_id','language','group','kind','version','rate','arm')};zz.update(result=serialize(r),known_truth_weight=serialize(known),known_truth_conditional_mass=serialize(known/r['total_weight']) if r['paths'] else None,target_length=120,decoded_length=len(plain),edit_errors=distance(truth,plain),exact=pred==truth,unknown=pred is None,known_truth_retained=known>0,old_edit_errors=old['edit_errors'],mass_certificate=cert);expected.append(zz);rows.append(zz)
  dr=disabled[key[:3]].parse(tokens);dr.pop('score_scope');oldr=dict(old['result']);oldr.pop('score_scope');assert serialize(dr)==oldr;baseline+=1
  if old['kind']=='natural' and key not in seen:
   seen.add(key);c,m,b,k,t=forward_oracle(key[0],tokens,graph.start,graph.transition,graph.rate,truth);assert (c,m,b,k,t)==(r['paths'],r['total_weight'],r['best_path_weight'],r['best_paths'],known);forward.append(dict(unit=old['unit'],version=old['version'],language=old['language'],rate=old['rate'],arm=old['arm'],positive_path_count_mass_bestscore_bestcount_truthmass_exact=True))
 assert expected==load(O/'units'/file.name),(file.name,'allfields')
 if (old['unit']+1)%8==0:dump(O/'audit_progress.json',dict(units=old['unit']+1,outputs=len(rows),seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
 if time.perf_counter()-begin>3600:dump(O/'audit_incomplete.json',dict(outputs=len(rows),gates_not_scored=True));sys.exit(2)
assert len(rows)==baseline==1504 and len(forward)==32
stats=[];keys=('language','version','rate','kind','arm')
for key in sorted({tuple(z[x] for x in keys) for z in rows}):
 rr=[z for z in rows if tuple(z[x] for x in keys)==key];n=len(rr);targets=sum(z['target_length'] for z in rr);E=sum(z['edit_errors'] for z in rr);oldE=sum(z['old_edit_errors'] for z in rr)
 stats.append(dict(zip(keys,key),messages=n,target_characters=targets,edit_errors=E,CER=E/targets,exact_messages=sum(z['exact'] for z in rr),unknown_messages=sum(z['unknown'] for z in rr),known_truth_missing=sum(not z['known_truth_retained'] for z in rr),decoded_characters=sum(z['decoded_length'] for z in rr),old_edit_errors=oldE,edit_error_delta=E-oldE,mass_categories=dict(sorted(Counter(z['mass_certificate']['category'] for z in rr).items())),truth_majority_certificates=sum(z['mass_certificate']['truth_unique_mass_maximizer_certified'] for z in rr)))
assert stats==load(O/'strata.json') and len(stats)==64
bykey={tuple(z[x] for x in keys):z for z in stats};targets=[bykey[l,v,'0.03','natural','MATCHING_BIGRAM'] for l in ('LA','EN') for v in ('v1','v2')];other=[bykey[l,v,'0.03','natural','OTHER_LANGUAGE_BIGRAM'] for l in ('LA','EN') for v in ('v1','v2')]
gates=dict(all_v2_zero_exact=all(z['exact'] for z in rows if z['version']=='v2' and z['rate']=='0'),matching_below_E212_each=all(z['edit_errors']<z['old_edit_errors'] for z in targets),ten_percent_each=all(z['CER']<=.1 for z in targets),all_truth_retained=all(z['known_truth_retained'] for z in rows),matching_below_other_each=all(a['CER']<b['CER'] for a,b in zip(targets,other)));s=load(O/'summary.json');assert s['gates']==gates and s['joint_recovery_gate']==all(gates.values()) and s['exact_messages']==sum(z['exact'] for z in rows)
dump(O/'forward_literal_oracle.json',forward);prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=33,all_output_fields_exact=1504,all_disabled_original_baselines_exact=1504,strata_exact=64,gates_exact=True,independent_literal_forward_cases=32,shared_qualified_E215_full_graph=True,independent_books_counts_weights_editdistance_aggregate=True,independent_forward_count_mass_bestscore_bestcount_truthmass=True,lex_extrema_verified_by_shared_qualified_graph_only=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'validation.json'),flush=True)