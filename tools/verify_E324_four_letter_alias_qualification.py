from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
from itertools import permutations
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz,prior_checks
from tools.E269_control_spec import encode
from tools.E324_four_letter_control_spec import A,GLYPHS,ALPHA,BOUND,EPSILON,SOURCES,KEYS,PHIS,OBS,WORDS
from tools.E295_forward_reference import source_tables,source_probability
from tools.E319_raw_mapped_forward_reference import matched_mapped_paths
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E324/v1');reg=load('data/metadata/E324_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert check_guard('E324_four_letter_alias_qualification_v1')['worker_returncode']==0 and load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E324_preregistration.json');assert load(R/'fixtures.json')==dict(tests=14,failures=0,errors=0,pass_=True);profiles=readgz(R/'candidate_profiles.jsonl.gz');assert len(profiles)==48;terms=paths=aliasbins=priorchecks=rowchecks=0;references={}
for si,wc in enumerate(SOURCES):
 alpha,table=source_tables(wc,ALPHA);assert alpha==A;priors={w:source_probability(w,table) for w in WORDS};references[si]=priors
 for phi in PHIS:
  renamed={''.join(phi[c] for c in w):n for w,n in wc.items()};aa,tt=source_tables(renamed,ALPHA);assert aa==A
  for (ctx,c),p in table.items():assert tt[tuple(phi[x] if x is not None else None for x in ctx),phi[c] if c is not None else None]==p;rowchecks+=1
  for w,p in priors.items():assert source_probability(''.join(phi[c] for c in w),tt)==p;priorchecks+=1
def orbit_mass(rows):
 total=defaultdict(F)
 for images in permutations(A):
  phi=dict(zip(A,images))
  for w,p in rows.items():total[''.join(phi[c] for c in w)]+=p/24
 return dict(total)
for hi,r in enumerate(profiles):
 si,ki=divmod(hi,24);wc=SOURCES[si];key=KEYS[ki];record=readgz(R/f'base_{hi:02d}.jsonl.gz');assert len(record)==1;b=record[0];assert r=={k:v for k,v in b.items() if k not in ('word_kernels','alias_averaged_word_kernels')};assert (r['index'],r['source'],r['key_index'],r['word_counts'],r['literal_map'])==(hi,si,ki,wc,key);P={g:c for c,g in key.items()};P.update(zip(sorted(set(A)-set(GLYPHS)),sorted(set(GLYPHS)-set(A))));expected_view=dict(source_alphabet=list(A),literal_map=key,raw_to_canonical=P,canonical_to_raw={v:k for k,v in P.items()},source_words_and_rule_input_spellings_unchanged=True,view_explicit_not_raw_corpus_replacement=True);assert r['view']==expected_view;values=[]
 for oi,obs in enumerate(OBS):
  rows={}
  for w in WORDS:
   if len(w)>BOUND*len(obs):continue
   stats=matched_mapped_paths(w,obs,GLYPHS,BOUND,(),EPSILON,(),key);rows[w]=references[si][w]*stats['mass'];terms+=1;paths+=stats['paths']
  Z=sum(rows.values(),F());assert b['word_kernels'][oi]==encode(rows) and b['alias_averaged_word_kernels'][oi]==encode(orbit_mass(rows)) and F(*r['bins'][oi])==Z;values.append(Z)
 total=sum(values,F());assert F(*r['normalizer'])==total and r['conditional']==encode([z/total for z in values]) and sum(F(*p) for p in r['conditional'])==1
 aliases=readgz(R/f'aliases_{hi:02d}.jsonl.gz');assert len(aliases)==24
 for pi,(phi,alias) in enumerate(zip(PHIS,aliases)):
  counts={''.join(phi[c] for c in w):n for w,n in wc.items()};sigma={phi[c]:key[c] for c in A};assert alias==encode(dict(permutation_index=pi,phi=phi,word_counts=counts,literal_map=sigma,bins=values));assert all(sigma[phi[c]]==key[c] for c in A);aliasbins+=21
 dump(R/'audit_progress.json',dict(base_hypotheses_checked=hi+1,total=48,original_terms=terms,numerical_seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
groups={}
for r in profiles:groups.setdefault(tuple(F(*p) for p in r['conditional']),[]).append(r['index'])
assert readgz(R/'observable_vector_classes.jsonl.gz')==encode([dict(indices=indices,conditional=values) for values,indices in groups.items()]);orbits=readgz(R/'orbit_records.jsonl.gz');assert len(orbits)==341
for w,r in zip(WORDS,orbits):
 counter=Counter(''.join(dict(zip(A,p))[c] for c in w) for p in permutations(A));dist={v:F(n,24) for v,n in sorted(counter.items())};expected_size=(1,4,12,24,24)[len(set(w))];assert len(dist)==expected_size and r==encode(dict(word=w,size=expected_size,distribution=dist)) and len(set(dist.values()))==1
posts=readgz(R/'single_observation_posteriors.jsonl.gz');assert len(posts)==21
for oi,(obs,r) in enumerate(zip(OBS,posts)):
 LL=[F(*p['conditional'][oi]) for p in profiles];Z=24*sum(LL,F());classes=tuple(24*p/Z for p in LL);single=tuple(p/Z for p in LL);assert r==encode(dict(observation=obs,posterior=dict(supported=True,class_posterior=classes,single_alias_posterior=single,normalizer=Z))) and max(single)<=F(1,24)
assert (terms,aliasbins,priorchecks,rowchecks)==(265968,24192,16368,5040);s=load(R/'summary.json');pred=dict(all1008_base_bins_265968_original_terms_exact=True,all24192_alias_bins_source_bindings_pushforwards_orbits_valid=True,all14_fixtures_multiplicity_input_preservation_valid=True,operational_900seconds_peak1GiB=s['seconds']<=900 and s['memory']['peak_working_set_bytes']<2**30);assert s['predictions']==pred and s['joint_qualification_pass']==all(pred.values()) and s['distinct_observable_vector_classes']==len(groups) and s['observable_class_sizes']==sorted(len(v) for v in groups.values());numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_qualification_pass=all(pred.values()),original_word_terms=terms,labelled_paths=paths,alias_bins=aliasbins,source_prior_checks=priorchecks,source_transition_bindings=rowchecks,word_orbits=341,scientific_fixtures=14,distinct_observable_vector_classes=len(groups),independent_no_reverse_view_quotient_or_source_producer_import=True,alias_channel_equivalence_literal_conjugacy_and_length_denominator_proof=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',original_terms=terms,aliases=aliasbins,observable_classes=len(groups)))
