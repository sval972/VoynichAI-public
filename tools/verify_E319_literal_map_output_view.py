from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E295_control_spec import SOURCES,CHANNELS,COMPARISONS
from tools.E295_forward_reference import matched_paths
from tools.E319_raw_mapped_forward_reference import matched_mapped_paths
from tools.E312_word_search_certificate_audit import SourceReference
from tools.E317_template_certificate_audit import audit_template_search
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E319/v1');reg=load('data/metadata/E319_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert check_guard('E319_literal_map_output_view_v1')['worker_returncode']==0 and load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E319_preregistration.json');assert load(R/'fixtures.json')==dict(tests=12,failures=0,errors=0,pass_=True);records=readgz(R/'case_records.jsonl.gz');assert len(records)==692 and records==readgz(R/'case_progress.jsonl.gz');old=readgz('results/E317/v1/case_records.jsonl.gz');refs={i:SourceReference(wc) for i,wc in enumerate(SOURCES)};maps=({'a':'a','b':'b'},{'a':'b','b':'a'},{'a':'x','b':'b'},{'a':'α','b':'ב'});terms=paths=0
for index,((si,ci,obs),r,before) in enumerate(zip(COMPARISONS,records,old)):
 assert (r['index'],r['source'],r['channel'])==(index,si,ci);ref=refs[si];c=CHANNELS[ci];a=r['analysis'];assert all(a[k]==before['analysis'][k] for k in ('mode','supported','winning_joint_mass'));assert audit_template_search(SOURCES[si],c,obs,a,ref,False)==r['certificate'];assert len(r['views'])==4
 for mi,(sigma,v) in enumerate(zip(maps,r['views'])):
  A=set(ref.A);G=set(sigma.values());P={glyph:letter for letter,glyph in sigma.items()};P.update(zip(sorted(A-G),sorted(G-A)));assert set(P)==set(P.values())==A|G;inverse={letter:glyph for glyph,letter in P.items()}
  def raw(text):return ''.join(inverse.get(letter,letter) for letter in text)
  expected=dict(source_alphabet=list(ref.A),literal_map=sigma,raw_to_canonical=P,canonical_to_raw=inverse,source_words_and_rule_input_spellings_unchanged=True,view_explicit_not_raw_corpus_replacement=True);assert v['provenance']==expected and (v['map_index'],v['raw_observation'],v['canonical_observation'])==(mi,raw(obs),obs);units=tuple(raw(u) for u in c['units']);rules=tuple((s,raw(u)) for s,u in c['rules']);assert v['raw_units']==list(units) and v['raw_rules']==encode(rules);digest=hashlib.sha256();Z=F();positive=[];nt=np=0
  for n in range(c['bound']*len(obs)+1):
   for letters in product(ref.A,repeat=n):
    word=''.join(letters);stats=matched_mapped_paths(word,raw(obs),units,c['bound'],rules,c['background'],c['weights'],sigma);canonical=matched_paths(word,obs,c['units'],c['bound'],c['rules'],c['background'],c['weights']);assert stats==canonical;digest.update(json.dumps(encode(dict(word=word,stats=stats)),sort_keys=True,separators=(',',':')).encode('utf-8'));joint=ref.prior(word)*stats['mass'];Z+=joint
    if joint:positive.append((joint,word))
    nt+=1;np+=stats['paths']
  best=min(positive,key=lambda pair:(-pair[0],pair[1])) if positive else (F(),None);assert (F(*v['exact_evidence']),F(*v['winning_joint_mass']),v['mode'],v['supported'],v['original_word_terms'],v['labelled_paths'],v['full_path_stats_sha256'])==(Z,best[0],best[1],bool(Z),nt,np,digest.hexdigest());assert (a['mode'],F(*a['winning_joint_mass']))==(best[1],best[0]);terms+=nt;paths+=np
 if (index+1)%64==0:dump(R/'audit_progress.json',dict(canonical_cases=index+1,terms=terms,numerical_seconds=time.perf_counter()-T))
 assert time.perf_counter()-T<=900
assert terms==280192 and paths==33248;s=load(R/'summary.json');pred=dict(all2768_mapped_modes_and_exact_evidence_agree=True,all280192_raw_fullpath_stats_33248_paths_exact=True,all12_fixtures_permutation_source_tie_provenance_valid=True,operational_900seconds_peak1GiB=s['seconds']<=900 and s['memory']['peak_working_set_bytes']<2**30);assert s['predictions']==pred and s['joint_qualification_pass']==all(pred.values());numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_qualification_pass=all(pred.values()),canonical_cases=692,mapped_cases=2768,original_word_terms=terms,labelled_paths=paths,scientific_fixtures=12,independent_no_view_mode_or_source_producer_import=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
