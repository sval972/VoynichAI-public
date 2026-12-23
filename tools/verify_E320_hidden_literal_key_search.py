from pathlib import Path
from fractions import Fraction as F
from math import prod
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.E269_control_spec import encode
from tools.E320_hidden_key_reference import OBS,KEYS,PROFILES,reference_table,draws
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E320/v1');reg=load('data/metadata/E320_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert check_guard('E320_hidden_key_inputs_v1')['worker_returncode']==0 and check_guard('E320_hidden_key_search_v1')['worker_returncode']==0;binding=load(R/'generator_binding.json');assert binding['registration_sha256']==sha('data/metadata/E320_preregistration.json') and binding['blind_sha256']==sha(R/'blind_input.json') and binding['answers_sha256']==sha(R/'answers.json');s=load(R/'producer_summary.json');assert s['answers_not_read'] and s['heldout_not_inspected_or_scored'] and s['blind_sha256']==binding['blind_sha256'] and s['candidate_sha256']==sha(R/'candidate_table.json') and s['decisions_sha256']==sha(R/'training_decisions.json');expected=reference_table();saved=load(R/'candidate_table.json');assert len(saved)==8
for r,e in zip(saved,expected):
 assert {k:v for k,v in r.items() if k!='provenance'}==encode(e);key=e['literal_map'];P={v:k for k,v in key.items()};P.update(zip(sorted(set('ab')-set(key.values())),sorted(set(key.values())-set('ab'))));assert r['provenance']==dict(source_alphabet=['a','b'],literal_map=key,raw_to_canonical=P,canonical_to_raw={v:k for k,v in P.items()},source_words_and_rule_input_spellings_unchanged=True,view_explicit_not_raw_corpus_replacement=True);assert 0<e['normalizer']<=1 and sum(e['conditional'],F())==1 and all(p>0 for p in e['conditional'])
groups={}
for i,e in enumerate(expected):groups.setdefault(e['observable_class'],[]).append(i)
assert len(groups)==4 and all(len(v)==2 for v in groups.values());vectors=[]
for cls,indices in groups.items():
 first,second=indices;assert expected[first]['bins']==expected[second]['bins'] and expected[first]['conditional']==expected[second]['conditional'];vectors.append(tuple(expected[first]['conditional']))
assert len(set(vectors))==4;answers=load(R/'answers.json');blind=load(R/'blind_input.json');assert len(answers)==len(blind)==12;decision=load(R/'training_decisions.json');assert decision==load(R/'decision_checkpoint.json') and len(decision)==36;correct={1:0,8:0,64:0};ambiguous={1:0,8:0,64:0};graded=[];at=0
for index,(a,b) in enumerate(zip(answers,blind)):
 si=index//6;mi=index%6//3;seed=10000*si+1000*mi+(701+index%3);world=f'W{index:02d}';assert a==dict(world=world,base_profile=si,key=mi,seed=seed,observable_class=[si,mi]) and b['world']==world;sample=draws(expected[si*2+mi]['conditional'],seed);assert b['training']==sample[:64] and len(b['heldout'])==64
 # Heldout contents deliberately remain ungraded/unscored; regeneration training only.
 for n in (1,8,64):
  r=decision[at];at+=1;LL=[prod((e['conditional'][OBS.index(obs)] for obs in b['training'][:n]),start=F(1)) for e in expected];total=sum(LL,F());post=[x/total for x in LL];best=max(LL);ties=[i for i,x in enumerate(LL) if x==best];classes=sorted(set(expected[i]['observable_class'] for i in ties));assert r==encode(dict(world=world,n=n,likelihoods=LL,posterior=post,tied_candidate_indices=ties,winning_observable_classes=classes,single_label_posterior_max=max(post),equivalent_aliases_retained=True));assert len(ties)>=2 and max(post)<=F(1,2);success=classes==[(si,mi)];correct[n]+=int(success);ambiguous[n]+=int(len(classes)>1);graded.append(dict(world=world,n=n,truth_observable_class=(si,mi),winning_observable_classes=classes,unique_observable_class_correct=success,unique_labelled_key=False))
assert time.perf_counter()-T<=300;pred=dict(all120_open_bins_8_conditional_profiles_exact=True,all36_blind_decisions_aliases_posterior_caps_valid=True,at_least10of12_n64_observable_classes_recovered=correct[64]>=10,operational_300seconds_peak512MiB=s['operational_300seconds_peak512MiB']);summary=dict(predictions=pred,joint_recovery_pass=all(pred.values()),worlds=12,decisions=36,correct_observable_classes=correct,multiple_observable_class_ties=ambiguous,unique_labelled_keys=0,source_alias_pairs=4,single_label_posterior_cap=[1,2],producer_seconds=s['seconds'],producer_memory=s['memory'],heldout_still_closed=True,no_native_or_general_language_key_claim=True);dump(R/'graded_records.json',encode(graded));dump(R/'summary.json',summary);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',**summary,independent_raw_mapped_forward_no_view_reverse_source_producer_import=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(summary)
