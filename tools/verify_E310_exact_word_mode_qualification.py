from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E307_control_spec import CASES
from tools.E295_forward_reference import source_tables,source_probability,matched_paths
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E310/v1');reg=load('data/metadata/E310_preregistration.json');audit=load('data/metadata/E310_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h,p
assert check_guard('E310_exact_word_mode_qualification_v1')['worker_returncode']==0;assert load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E310_preregistration.json') and load(R/'fixtures.json')==dict(tests=8,errors=0,failures=0,pass_=True)
records=readgz(R/'mode_records.jsonl.gz');terms=readgz(R/'exact_original_terms.jsonl.gz');cont=readgz(R/'source_continuation_records.jsonl.gz');groups=readgz(R/'prefix_group_modes.jsonl.gz');assert len(records)==len(groups)==64 and len(terms)==462;paths=0;terms_checked=0;cont_checked=0;groups_checked=0
for case,r,g in zip(CASES,records,groups):
 c=case['channel'];raw=case['observation'];A,table=source_tables(case['word_counts'],F(1,10));assert r['index']==g['case']==case['index'];a=r['analysis'];rows=[row for row in terms if row['case']==case['index']];expected_words=[''.join(chars) for n in range(c['bound']*len(raw)+1) for chars in product(A,repeat=n)];assert [row['word'] for row in rows]==expected_words;positive=[]
 for row in rows:
  word=row['word'];pi=source_probability(word,table);stats=matched_paths(word,raw,c['units'],c['bound'],c['rules'],c['background'],c['weights']);q=stats['mass'];paths+=stats['paths'];assert (F(*row['source_prior']),F(*row['channel_probability']),F(*row['joint_mass']))==(pi,q,pi*q);terms_checked+=1
  if q:positive.append((pi*q,word))
 winner=min(positive,key=lambda p:(-p[0],p[1])) if positive else (F(),None);assert a['mode']==winner[1] and F(*a['winning_joint_mass'])==winner[0] and a['supported']==bool(positive) and a['exact_word_mode'] and a['no_evidence_or_posterior_claim'] and 'posterior' not in a
 for row in a['candidates']:
  pi=source_probability(row['word'],table);q=matched_paths(row['word'],raw,c['units'],c['bound'],c['rules'],c['background'],c['weights'])['mass'];assert (F(*row['source_prior']),F(*row['channel_probability']),F(*row['joint_mass']))==(pi,q,pi*q)
 cs=[row for row in cont if row['case']==case['index']];contexts=[(None,None)]+[(None,c) for c in A]+list(product(A,repeat=2));assert [(tuple(row['context']),row['remaining']) for row in cs]==[(ctx,t) for ctx in contexts for t in range(c['bound']+1)];seen_groups={}
 for row in cs:
  ctx=tuple(row['context']);t=row['remaining'];values=[]
  for chars in product(A,repeat=t):
   tail=''.join(chars);mass=F(1);at=ctx
   for char in (*tail,None):mass*=table[at,char];at=at[1],char
   values.append((mass,tail))
  expect=min(values,key=lambda p:(-p[0],p[1]));assert (F(*row['mass']),row['tail'])==expect;cont_checked+=1;sig=tuple(table[ctx,c] for c in (*A,None)),ctx[1]
  if row['group'] not in seen_groups:seen_groups[row['group']]=sig
  assert seen_groups[row['group']]==sig
 assert len(set(seen_groups.values()))==len(seen_groups)==g['computation_groups'] and g['source_contexts']==len(contexts)
 explicit={}
 for n in range(1,c['bound']+1):
  for chars in product(A,repeat=n):
   word=''.join(chars);mask=tuple(i for i,(s,u) in enumerate(c['rules']) if word.startswith(s));key=n,mask;pi=source_probability(word,table)
   if key not in explicit or pi>explicit[key][0] or pi==explicit[key][0] and word<explicit[key][1]:explicit[key]=pi,word
 actual={ast.literal_eval(k):(F(*v[0]),v[1]) for k,v in g['modes'].items()};assert actual==explicit;groups_checked+=len(explicit)
 if time.perf_counter()-T>900:raise RuntimeError('registered independent exactmode math cap')
s=load(R/'summary.json');pred=dict(all64_exact_global_word_modes_support_winning_mass=True,all_context_continuation_and_prefix_group_modes_exact=True,all8_fixtures_word_vs_path_underflow_source_isolation=True,operational_300seconds_1GiB=s['seconds']<=300 and s['memory']['peak_working_set_bytes']<2**30)
assert s['predictions']==pred and s['joint_word_mode_qualification_pass']==all(pred.values()) and s['labelled_writing_paths']==paths and s['source_continuation_checks']==cont_checked and s['prefix_group_mode_checks']==groups_checked
numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_word_mode_qualification_pass=all(pred.values()),cases=64,exact_original_terms=terms_checked,labelled_writing_paths=paths,source_continuation_checks=cont_checked,prefix_group_mode_checks=groups_checked,scientific_fixtures=8,no_mode_max_trie_or_source_producer_import=True,exact_arithmetic_no_posterior_claim=True,prior_unique_hash_checks=len(prior),numerical_seconds=numerical,total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
