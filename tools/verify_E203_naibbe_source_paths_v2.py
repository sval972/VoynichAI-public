from pathlib import Path
import sys,ast,json,unittest,time,math
from fractions import Fraction
from collections import defaultdict,Counter
import unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E203/v2');r=load('data/metadata/E203_preregistration_v2.json');assert not (O/'validation.json').exists();start=time.perf_counter()
for group in ('inputs','code'):
 for p,h in r[group].items():assert sha(p)==h
q=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_naibbe_table_audit','tests.test_naibbe_join_controls','tests.test_naibbe_source_paths']));assert q.wasSuccessful() and q.testsRun==58
u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf8').splitlines()];choices=defaultdict(list)
for x in u:
 if x['active']:choices[x['ciphertext']].append(dict(plaintext=x['plaintext'],ciphertext=x['ciphertext'],codes=[x['code']]))
for x in b:
 if x['active'] and x['v2_safe']:choices[x['ciphertext']].append(dict(plaintext=x['plaintext'],ciphertext=x['ciphertext'],codes=[x['prefix_code'],x['suffix_code']]))
def plans(glyph):
 candidates=defaultdict(list)
 for x in choices.get(glyph,[]):candidates[x['plaintext']].append([x])
 for j in range(1,len(glyph)):
  for left in choices.get(glyph[:j],[]):
   for right in choices.get(glyph[j:],[]):candidates[left['plaintext']+right['plaintext']].append([left,right])
 order=lambda p:(len(p),tuple(z['ciphertext'] for z in p),tuple(c for z in p for c in z['codes']))
 return {t:sorted(ps,key=order)[0] for t,ps in sorted(candidates.items())}
class AlternateRandom:
 def __init__(self,values,prefix):self.values=iter(values);self.prefix=prefix;self.log=[];self.draws=0;self.shuffles=0;self.expected=len(values)
 def random(self):
  x=next(self.values);assert 0<=x<1;self.draws+=1;self.log.append(dict(operation='random',value=x));return x
 def shuffle(self,deck):
  assert self.shuffles==0;original=list(deck);counts=Counter(deck);counts.subtract(self.prefix);assert min(counts.values())>=0;tail=[]
  for card in original:
   if counts[card]>0:tail.append(card);counts[card]-=1
  deck[:]=self.prefix+tail;assert Counter(deck)==Counter(original);self.shuffles+=1;self.log.append(dict(operation='shuffle',input_deck=original,output_deck=list(deck),requested_prefix=self.prefix))
def source_env(path,rng):
 tree=ast.parse(Path(path).read_text(encoding='utf-8-sig'));env={'random':rng,'defaultdict':defaultdict,'unicodedata':unicodedata,'ALPHABET':list('abcdefghijklmnopqrstuvwxyz')};names={'generate_placeholder_tables','respace_plaintext','create_card_deck','encrypt_naibbe','clean_line','respace_line','build_bigram_catalog'};selected=[]
 for node in tree.body:
  if isinstance(node,ast.FunctionDef) and node.name in names:selected.append(node)
  elif isinstance(node,ast.Assign):
   try:v=ast.literal_eval(node.value)
   except (ValueError,TypeError):continue
   for t in node.targets:
    if isinstance(t,ast.Name):env[t.id]=v
 exec(compile(ast.Module(body=selected,type_ignores=[]),'independent source-path AST selector','exec'),env);env['ambiguity_retries']=0;return env
rows=load('results/E201/v1/table_rows.json');mapping={x['code']:x['glyphs'] for x in rows};cases=load('results/E202/v1/summary.json')['first20_counterexamples']['inverse_nonunique'];saved=load(O/'witnesses.json');assert len(saved)==len(cases)==20;plan_count=0;runs=0;mass_values=[]
for record,case in zip(saved,cases):
 assert record['case_index']==case['case_index'] and record['ciphertext']==case['ciphertext'] and record['E202_known_truth']==case['truth'] and record['E202_decoder_rendered']==case['published_rendered'];ps=plans(case['ciphertext']);assert len(ps)>=2 and record['distinct_plaintext_streams']==len(ps);assert set(ps)==set(case['one_token_readings']+case['two_token_readings']);assert [x['plaintext'] for x in record['alternatives']]==list(ps)
 for alt in record['alternatives']:
  text=alt['plaintext'];plan=ps[text];assert alt['plan']==plan;prefix=[code.split('_')[1] for x in plan for code in x['codes']];lengths=[len(x['plaintext']) for x in plan];values=[];massother=Fraction(1)
  for j,length in enumerate(lengths):
   assert length in (1,2)
   if length==1 and j==len(lengths)-1:continue
   values.append(.0 if length==1 else .99);massother*=Fraction(17 if length==1 else 19,36)
  if len(lengths)==2:values.append(.0);massother*=Fraction(3,100)
  assert [x['source'] for x in alt['sources']]==['v1','v2']
  for out in alt['sources']:
   file='06_naibbe.py' if out['source']=='v1' else '07_naibbe_v2.py';rng=AlternateRandom(values,prefix);e=source_env('data/raw/LR007_naibbe/v2_sources/'+file,rng);assert e['RESPACING']==17 and e['SPACE_REMOVAL_RATE']==.03 and e['UNAMBIGUOUS'] and e['USE_78_CARD_DECK'] is (out['source']=='v2');e['unigram_glyphs']={x['glyphs'] for x in rows if x['code'].startswith('unigram_')};e['placeholder_to_glyph']=mapping
   if 'build_bigram_catalog' in e:e['bigram_catalog']=e['build_bigram_catalog'](e['ALPHABET'],e['TABLES'],mapping)
   normalized=e['clean_line'](text);assert normalized==text;tokens=e['encrypt_naibbe'](normalized,e['generate_placeholder_tables'](),mapping,use_78=e['USE_78_CARD_DECK'],pre_plaintext_file=None);cipher=e['respace_line'](' '.join(tokens),e['SPACE_REMOVAL_RATE']);assert cipher==case['ciphertext'] and tokens==[x['ciphertext'] for x in plan] and e['ambiguity_retries']==0 and rng.draws==rng.expected and rng.shuffles==1
   weights=e['CARD_WEIGHTS'][e['USE_78_CARD_DECK']];counts=Counter(prefix);numer=math.prod(math.factorial(weights[t])//math.factorial(weights[t]-c) for t,c in counts.items());denom=math.factorial(sum(weights.values()))//math.factorial(sum(weights.values())-len(prefix));mass=massother*Fraction(numer,denom);assert mass>0;mass_values.append(mass);assert out==dict(source=out['source'],default_deck_cards=sum(weights.values()),plaintext=text,normalized=text,ciphertext_tokens=tokens,ciphertext=cipher,decoder_rendered=case['published_rendered'],ambiguity_retries=0,RNG_trace=rng.log,path_mass_numerator=mass.numerator,path_mass_denominator=mass.denominator,selected_source_functions_only=True);runs+=1
  plan_count+=1
# Independently reconstruct original BASIC/compound output with exact row order, no source adapter.
reverse={s:{} for s in ('unigram','prefix','suffix')};types=set()
for row in rows:s,t,l=row['code'].split('_');reverse[s][row['glyphs']]=l;types.add(row['glyphs'])
def ordinary(token):
 if token in reverse['unigram']:return reverse['unigram'][token]
 pairs=[]
 for j in range(1,len(token)):
  if token[:j] in reverse['prefix'] and token[j:] in reverse['suffix']:
   v=reverse['prefix'][token[:j]]+reverse['suffix'][token[j:]]
   if v not in pairs:pairs.append(v)
 return '[?]' if not pairs else pairs[0] if len(pairs)==1 else '('+'|'.join(pairs)+')'
for case in cases:
 out=ordinary(case['ciphertext'])
 if out=='[?]':
  opts=[]
  for j in range(1,len(case['ciphertext'])):
   left,right=case['ciphertext'][:j],case['ciphertext'][j:]
   if left in types and right in types:
    a,b=ordinary(left),ordinary(right)
    if a!='[?]' and b!='[?]':opts.append((abs(len(left)-len(right)),j,a+' '+b))
  opts.sort();values=([opts[0][2]+'*']+[x[2] for x in opts[1:]]) if opts else [];out='[?]' if not values else values[0] if len(values)==1 else '('+'|'.join(values)+')'
 assert out==case['published_rendered']
summary=dict(witness_cases=20,distinct_alternative_plans=plan_count,source_encoder_runs=runs,source_versions=['v1','v2'],gates=dict(twenty_fixed_witness_cases=True,every_case_multiple_distinct_streams=True,all_plans_source_reachable=True,all_selected_paths_positive_mass=True,all_shared_decoder_outputs_match=True),outcome_informed_constructive_verification=True,empirical_frequency_or_language_posterior=False,new_native_or_corpus_exposure=False,joint_constructive_pass=True);assert load(O/'summary.json')==summary;prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=58,witness_cases=20,alternative_plans=plan_count,source_encoder_runs=runs,all_source_traces_tokens_outputs_exact=True,independent_AST_selector_and_RNG=True,independent_falling_factorial_path_masses=True,all_masses_positive=True,independent_decoder_policy_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start,new_native_or_corpus_exposure=False));print(load(O/'validation.json'))
