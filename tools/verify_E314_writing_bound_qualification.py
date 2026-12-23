from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E295_control_spec import SOURCES,CHANNELS,COMPARISONS
from tools.E295_forward_reference import matched_paths
from tools.E312_word_search_certificate_audit import SourceReference
from tools.E314_writing_bound_certificate_audit import audit_writing_search,writing_bound,first_upper
from tools.E314_first_event_proof import actual_first_event
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E314/v1');reg=load('data/metadata/E314_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert check_guard('E314_writing_bound_qualification_v1')['worker_returncode']==0 and load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E314_preregistration.json');assert load(R/'fixtures.json')==dict(tests=24,failures=0,errors=0,pass_=True)
records=readgz(R/'case_records.jsonl.gz');proofs=readgz(R/'proof_records.jsonl.gz');old=readgz('results/E312/v1/case_records.jsonl.gz');assert len(records)==len(proofs)==len(old)==692 and records==readgz(R/'case_progress.jsonl.gz');refs={si:SourceReference(wc) for si,wc in enumerate(SOURCES)};terms=paths=prefixchecks=modebounds=0
for index,((si,ci,obs),r,proof,before) in enumerate(zip(COMPARISONS,records,proofs,old)):
 assert (r['index'],r['source'],r['channel'],r['observation'])==(index,si,ci,obs) and proof['index']==index;c=CHANNELS[ci];ref=refs[si];N=c['bound']*len(obs);rows=proof['rows'];expected=[''.join(chars) for n in range(N+1) for chars in product(ref.A,repeat=n)];assert [row['word'] for row in rows]==expected;bounds={}
 for row in rows:
  word=row['word'];pm,ctx=ref.prefix(word);new=writing_bound(ref,c,obs,word,pm,ctx,N);source=pm*ref.bounded(ref.groups[ctx],N-len(word));assert 0<=new<=source and (F(*row['writing_bound']),F(*row['source_bound']))==(new,source);bounds[word]=new;pi=ref.prior(word);f=matched_paths(word,obs,c['units'],c['bound'],c['rules'],c['background'],c['weights']);q=f['mass'];first=actual_first_event(word,obs,c);assert (F(*row['source_prior']),F(*row['channel_probability']),F(*row['joint_mass']))==(pi,q,pi*q) and (F(*row['actual_first_matching_event']) if first is not None else row['actual_first_matching_event'])==first;assert first is None or q<=first<=1;terms+=1;paths+=f['paths']
 for row in rows:
  word=row['word'];joint=F(*row['joint_mass'])
  for k in range(len(word)+1):
   pre=word[:k];assert joint<=bounds[pre];prefixchecks+=1
   if pre and obs:assert F(*row['actual_first_matching_event'])<=first_upper(c,obs,pre,len(word))
 a=r['analysis'];assert a['complete'] and a['mode']==before['analysis']['mode'] and a['winning_joint_mass']==before['analysis']['winning_joint_mass'];v=audit_writing_search(SOURCES[si],c,obs,a,ref,True);assert r['audit']==v;modebounds+=v['prefix_bound_checks'];assert time.perf_counter()-T<=900
assert terms==70048;limits=readgz(R/'limit_certificates.jsonl.gz');assert len(limits)==2
for si,r in enumerate(limits):
 c=dict(units=('x',),bound=2,rules=(),weights=(),background=F(1,1000));assert r['source']==si and not r['analysis']['complete'];assert audit_writing_search(SOURCES[si],c,'xx',r['analysis'],refs[si],True)==r['audit']
s=load(R/'summary.json');pred=dict(all692_exact_global_modes_match_frozen_E312=True,all70048_proofs_prefix_inequalities_bounds_and_certificates_valid=True,all24_fixtures_and_two_limit_frontiers_pass=True,operational_300seconds_1GiB=s['seconds']<=300 and s['memory']['peak_working_set_bytes']<2**30);assert s['predictions']==pred and s['joint_qualification_pass']==all(pred.values()) and (s['labelled_paths'],s['original_prefix_joint_bound_checks'],s['search_prefix_bound_checks'])==(paths,prefixchecks,modebounds);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_qualification_pass=all(pred.values()),cases=692,exact_original_terms=terms,labelled_paths=paths,original_prefix_joint_bound_checks=prefixchecks,search_prefix_bound_checks=modebounds,scientific_fixtures=24,deliberate_limits=2,independent_all_length_subsetmax_no_producer_search_source_bound_import=True,no_evidence_posterior_or_native_claim=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
