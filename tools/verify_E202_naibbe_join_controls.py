"""Independent fixed fixture selection, trie inverse, expression algebra and published decoder policy."""
from pathlib import Path
import sys,json,gzip,time,ast,re,unittest
from collections import defaultdict,Counter
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E202/v1');r=load('data/metadata/E202_preregistration.json');assert not (O/'validation.json').exists()
for group in ('inputs','code'):
 for p,h in r[group].items():assert sha(p)==h
q=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_naibbe_table_audit','tests.test_naibbe_join_controls']));assert q.wasSuccessful() and q.testsRun==42
start=time.perf_counter();u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf8').splitlines()];active=tuple(chr(x) for x in range(97,123) if chr(x) not in 'jkw');group=defaultdict(list);legal=defaultdict(set);fixtures=[]
for x in u:
 if x['active']:fixtures.append(dict(kind='U',codes=[x['code']],plaintext=x['plaintext'],ciphertext=x['ciphertext']));legal[x['ciphertext']].add(x['plaintext'])
for x in b:
 if x['active'] and x['v2_safe']:group[x['plaintext']].append(x);legal[x['ciphertext']].add(x['plaintext'])
for a in active:
 for c in active:
  x=sorted(group[a+c],key=lambda z:(z['prefix_code'],z['suffix_code']))[0];fixtures.append(dict(kind='B',codes=[x['prefix_code'],x['suffix_code']],plaintext=x['plaintext'],ciphertext=x['ciphertext']))
assert len(fixtures)==667 and fixtures==load(O/'fixtures.json');trie={}
for glyph,plains in legal.items():
 node=trie
 for ch in glyph:node=node.setdefault(ch,{})
 node[None]=set(plains)
def inverse(glyph):
 node=trie;two=set()
 for j,ch in enumerate(glyph):
  if ch not in node:break
  node=node[ch]
  if j+1<len(glyph):
   for a in node.get(None,set()):
    for c in legal.get(glyph[j+1:],set()):two.add(a+c)
 return sorted(legal.get(glyph,set())),sorted(two)
# Stack algebra parser: union has lower precedence than concatenation, marker/space carry no letters.
def expand(text):
 if text=='[?]':return []
 tokens=re.findall(r'[a-z]+|[()|* ]',text);assert ''.join(tokens)==text;stack=[];values={''};branches=set();has_atom=False
 for token in tokens:
  if token==' ':continue
  if token=='*':assert has_atom;continue
  if token=='(':
   stack.append((values,branches,has_atom));values={''};branches=set();has_atom=False
  elif token=='|':
   assert has_atom;branches.update(values);values={''};has_atom=False
  elif token==')':
   assert stack and has_atom;inner=branches|values;old,branches,old_atom=stack.pop();values={a+b for a in old for b in inner};has_atom=True
  else:values={a+token for a in values};has_atom=True
 assert has_atom and not stack
 return sorted(branches|values)
# Independently reconstruct supplied last-write maps and branch policy, retaining rendered order.
rows=load('results/E201/v1/table_rows.json');maps={s:{} for s in ('unigram','prefix','suffix')};types=set()
for x in rows:s,t,l=x['code'].split('_');maps[s][x['glyphs']]=l;types.add(x['glyphs'])
def ordinary(token):
 if token in maps['unigram']:return maps['unigram'][token]
 options=[]
 for j in range(1,len(token)):
  if token[:j] in maps['prefix'] and token[j:] in maps['suffix']:
   p=maps['prefix'][token[:j]]+maps['suffix'][token[j:]]
   if p not in options:options.append(p)
 return '[?]' if not options else options[0] if len(options)==1 else '('+'|'.join(options)+')'
def published(token):
 first=ordinary(token)
 if first!='[?]':return first
 matches=[]
 for j in range(1,len(token)):
  left,right=token[:j],token[j:]
  if left not in types or right not in types:continue
  ld,rd=ordinary(left),ordinary(right)
  if ld!='[?]' and rd!='[?]':matches.append((abs(len(left)-len(right)),j,ld+' '+rd))
 if not matches:return '[?]'
 matches=sorted(matches);strings=[matches[0][2]+'*']+[x[2] for x in matches[1:]]
 return strings[0] if len(strings)==1 else '('+'|'.join(strings)+')'
assert load(O/'isolated_controls.json')==[ordinary(x['ciphertext']) for x in fixtures] and all(ordinary(x['ciphertext'])==x['plaintext'] for x in fixtures)
# Cross-check parser scientific fixtures through the separate stack implementation.
for expr,answer in [('abc',['abc']),('a bc*',['abc']),('(ab|cd)',['ab','cd']),('(a (bc|de)*|f)',['abc','ade','f']),('(a|b)(c|d)',['ac','ad','bc','bd']),('(a|a)',['a']),('[?]',[])]:assert expand(expr)==answer
counters={k:Counter() for k in ('UU','UB','BU','BB')};examples={k:[] for k in ('published_missing_truth','published_nonunique','inverse_nonunique')};n=0
with gzip.open(O/'joined_cases.jsonl.gz','rt',encoding='utf8') as stream:
 for line in stream:
  x=json.loads(line);i,j=divmod(n,667);left,right=fixtures[i],fixtures[j];glyph=left['ciphertext']+right['ciphertext'];truth=left['plaintext']+right['plaintext'];kind=left['kind']+right['kind'];pub=published(glyph);opts=expand(pub);one,two=inverse(glyph);assert truth in two;union=sorted(set(one)|set(two))
  def category(vals):return 'unknown' if not vals else 'wrong_only' if truth not in vals else 'unique_correct' if vals==[truth] else 'ambiguous_with_truth'
  pc,ic=category(opts),category(union);expected=dict(case_index=n,left=i,right=j,kind=kind,ciphertext=glyph,truth=truth,ordinary_rendered=ordinary(glyph),published_rendered=pub,published_readings=opts,one_token_readings=one,two_token_readings=two,published_category=pc,inverse_category=ic,left_CSV_fragment=left['ciphertext'] in types,right_CSV_fragment=right['ciphertext'] in types);assert x==expected,(n,x,expected);z=counters[kind];z['cases']+=1;z['published_'+pc]+=1;z['inverse_'+ic]+=1;z['both_CSV_fragments']+=int(expected['left_CSV_fragment'] and expected['right_CSV_fragment']);z['ordinary_output_nonunknown']+=int(expected['ordinary_rendered']!='[?]')
  for name,flag in [('published_missing_truth',truth not in opts),('published_nonunique',opts!=[truth]),('inverse_nonunique',union!=[truth])]:
   if flag and len(examples[name])<20:examples[name].append(expected)
  n+=1
  if n%4096==0:
   elapsed=time.perf_counter()-start;dump(O/'verification_progress.json',dict(cases=n,total=444889,seconds=elapsed));print(dict(cases=n,seconds=elapsed),flush=True)
   if elapsed>1200:dump(O/'verification_incomplete.json',dict(cases=n,seconds=elapsed));raise RuntimeError('operational verification cap')
assert n==444889;total=Counter()
for z in counters.values():total.update(z)
expected=dict(full_budget_completed=True,fixtures=667,cases=n,counts_by_kind={k:dict(v) for k,v in counters.items()},total=dict(total),first20_counterexamples=examples,predicates=dict(published_contains_truth_all=not examples['published_missing_truth'],published_unique_truth_all=not examples['published_nonunique'],qualified_inverse_unique_truth_all=not examples['inverse_nonunique']),correctness_true_stream_in_every_two_token_inverse=True,known_join_intervention_not_stochastic_frequency=True,new_corpus_or_native_exposure=False);expected['joint_recovery_pass']=all(expected['predicates'].values());assert load(O/'summary.json')==expected;prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=42,isolated_controls=667,joined_cases=n,independent_character_trie_inverse=True,independent_stack_expression_parser=True,independent_published_branch_policy=True,all_rows_counters_predicates_counterexamples_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start,new_native_or_corpus_exposure=False));print(load(O/'validation.json'))
