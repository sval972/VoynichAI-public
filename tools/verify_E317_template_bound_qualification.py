from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E295_control_spec import SOURCES,CHANNELS,COMPARISONS
from tools.E295_forward_reference import matched_paths
from tools.E312_word_search_certificate_audit import SourceReference
from tools.E314_writing_bound_certificate_audit import writing_bound as first_bound
from tools.E317_template_bound_reference import enumerate_templates,template_key,ConstrainedReference,merge_prefix,denominator_lower,word_template_mass,template_sum
from tools.E317_template_certificate_audit import audit_template_search
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E317/v1');reg=load('data/metadata/E317_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert check_guard('E317_template_bound_qualification_v1')['worker_returncode']==0 and load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E317_preregistration.json');assert load(R/'fixtures.json')==dict(tests=24,failures=0,errors=0,pass_=True)
records=readgz(R/'case_records.jsonl.gz');proofs=readgz(R/'proof_records.jsonl.gz');old=readgz('results/E314/v1/case_records.jsonl.gz');assert len(records)==len(proofs)==len(old)==692 and records==readgz(R/'case_progress.jsonl.gz');refs={si:SourceReference(wc) for si,wc in enumerate(SOURCES)};constraints={si:ConstrainedReference(ref) for si,ref in refs.items()};seen={};terms=paths=prefixchecks=maskchecks=templatecount=searchbounds=0
for index,((si,ci,obs),r,proof,before) in enumerate(zip(COMPARISONS,records,proofs,old)):
 assert (r['index'],r['source'],r['channel'],r['observation'])==(index,si,ci,obs) and proof['index']==index;ref=refs[si];c=CHANNELS[ci];N=c['bound']*len(obs);templates=enumerate_templates(ref.A,c,obs);saved=proof['templates'];assert len(saved)==len(templates) and {template_key(t) for t in saved}=={template_key(t) for t in templates};templatecount+=len(templates);rows=proof['rows'];assert [row['word'] for row in rows]==[''.join(chars) for n in range(N+1) for chars in product(ref.A,repeat=n)];bounds={}
 for row in rows:
  word=row['word'];pm,ctx=ref.prefix(word);first=first_bound(ref,c,obs,word,pm,ctx,N);full=template_sum(ref,c,obs,word,pm,ctx,N,templates);new=min(first,full);assert (F(*row['first_action_bound']),F(*row['template_sum_upper']),F(*row['combined_bound']))==(first,full,new) and 0<=new<=first;bounds[word]=new
  for t in templates:
   merged=merge_prefix(t,word)
   if merged is None:continue
   pattern=merged[len(word):];key=si,ctx,pattern
   if key not in seen:
    ex=constraints[si].exhaustive(ctx,pattern);assert constraints[si].maximum(ref.groups[ctx],pattern)==ex;seen[key]=ex
  pi=ref.prior(word);f=matched_paths(word,obs,c['units'],c['bound'],c['rules'],c['background'],c['weights']);qt,pt=word_template_mass(word,templates,c);assert (qt,pt)==(f['mass'],f['paths']) and (F(*row['source_prior']),F(*row['channel_probability']),F(*row['joint_mass']))==(pi,qt,pi*qt);terms+=1;paths+=pt
  for t in templates:
   if len(t['pattern'])!=len(word) or any(s is not None and s!=w for s,w in zip(t['pattern'],word)):continue
   for k in range(len(word)+1):
    merged=merge_prefix(t,word[:k]);den,masks=denominator_lower(c,merged,t['starts'])
    for at,mask in zip(t['starts'],masks):assert set(mask)<=set(ri for ri,(s,u) in enumerate(c['rules']) if word.startswith(s,at));maskchecks+=1
 for row in rows:
  for k in range(len(row['word'])+1):assert F(*row['joint_mass'])<=bounds[row['word'][:k]];prefixchecks+=1
 a=r['analysis'];assert a['complete'] and a['mode']==before['analysis']['mode'] and a['winning_joint_mass']==before['analysis']['winning_joint_mass'];v=audit_template_search(SOURCES[si],c,obs,a,ref,True);assert r['audit']==v;searchbounds+=v['prefix_bound_checks'];assert time.perf_counter()-T<1800
assert terms==70048;con=readgz(R/'constraint_reference_records.jsonl.gz');actual={(r['source'],tuple(r['context']),tuple(r['pattern'])):F(*r['maximum']) for r in con};assert actual==seen and len(actual)==len(con);limits=readgz(R/'limit_certificates.jsonl.gz');assert len(limits)==2
for si,r in enumerate(limits):
 c=dict(units=('x',),bound=2,rules=(),weights=(),background=F(1,1000));assert r['source']==si and not r['analysis']['complete'];assert audit_template_search(SOURCES[si],c,'xx',r['analysis'],refs[si],True)==r['audit']
s=load(R/'summary.json');pred=dict(all692_global_modes_support_jointmass_exact_E314=True,all70048_template_path_prefix_constraint_and_tree_proofs_valid=True,all24_fixtures_two_searchlimits_and_template_limit_valid=True,operational_900seconds_1GiB=s['seconds']<=900 and s['memory']['peak_working_set_bytes']<2**30);assert s['predictions']==pred and s['joint_qualification_pass']==all(pred.values()) and (s['labelled_paths'],s['labelled_templates'],s['original_prefix_joint_bound_checks'],s['guaranteed_rule_subset_checks'],s['constrained_source_checks'],s['search_prefix_bound_checks'])==(paths,templatecount,prefixchecks,maskchecks,len(seen),searchbounds);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_qualification_pass=all(pred.values()),cases=692,exact_original_terms=terms,labelled_paths=paths,labelled_templates=templatecount,original_prefix_joint_bound_checks=prefixchecks,guaranteed_rule_subset_checks=maskchecks,constrained_source_checks=len(seen),search_prefix_bound_checks=searchbounds,scientific_fixtures=24,deliberate_searchlimits=2,independent_no_producer_template_source_constraint_bound_search_import=True,all_templates_summed_no_producer_partialsum_shortcut=True,template_sum_not_evidence_or_wordmass=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
