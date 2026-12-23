from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import prod
import sys,time
sys.path.insert(0,str(Path.cwd()))
sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E320_hidden_key_reference import OBS
from tools.E295_forward_reference import source_tables,source_probability
from tools.E319_raw_mapped_forward_reference import matched_mapped_paths
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E323/v1');reg=load('data/metadata/E323_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert check_guard('E323_hidden_key_heldout_word_v1')['worker_returncode']==0 and load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E323_preregistration.json');table=load('results/E320/v1/candidate_table.json');decisions=load('results/E320/v1/training_decisions.json');blind=load('results/E320/v1/blind_input.json');answers=load('results/E320/v1/answers.json');saved=readgz(R/'candidate_word_kernels.jsonl.gz');assert len(saved)==8;kernels=[];terms=0
for hi,r in enumerate(table):
 A,source=source_tables(r['word_counts'],F(1,10));bins=[]
 for oi,obs in enumerate(OBS):
  rows={}
  for n in range(2*len(obs)+1):
   for letters in product(A,repeat=n):
    w=''.join(letters);rows[w]=source_probability(w,source)*matched_mapped_paths(w,obs,('x','y'),2,(),F(1,5),(),r['literal_map'])['mass']/F(*r['normalizer']);terms+=1
  assert sum(rows.values(),F())==F(*r['conditional'][oi]);bins.append(rows)
 assert saved[hi]==encode(dict(candidate=hi,bins=bins));kernels.append(bins)
records=readgz(R/'word_mixture_records.jsonl.gz');assert len(records)==36 and records==readgz(R/'mixture_progress.jsonl.gz');old=readgz('results/E321/v1/mixture_progress.jsonl.gz');assert len(old)==reg['resume_prefix_count'] and records[:len(old)]==old;scores=load(R/'heldout_predictions.json');assert len(scores)==36;improved={1:0,8:0,64:0};graded=[];flip=str.maketrans('ab','ba');nonempty=0
for decision,record,score in zip(decisions,records,scores):
 post=[F(*p) for p in decision['posterior']];assert (record['world'],record['n'],score['world'],score['n'])==(decision['world'],decision['n'],decision['world'],decision['n']);assert len(record['bins'])==15;Zs=[]
 for oi,(obs,b) in enumerate(zip(OBS,record['bins'])):
  rows={w:sum((post[h]*kernels[h][oi][w] for h in range(8)),F()) for w in kernels[0][oi]};Z=sum(rows.values(),F());P={w:p/Z for w,p in rows.items()};maximum=max(P.values());ties=sorted(w for w,p in P.items() if p==maximum);pairs={}
  for w,p in P.items():pair=tuple(sorted({w,w.translate(flip)}));pairs[pair]=pairs.get(pair,F())+p
  expected=dict(observation=obs,predictive_evidence=Z,word_posterior=P,mode=ties[0],mode_ties=ties,word_posterior_max=maximum,wordpairs=[dict(words=pair,posterior=p) for pair,p in sorted(pairs.items())],wordpair_posterior_max=max(pairs.values()));assert b==encode(expected) and sum(P.values(),F())==1
  if obs:assert all(P[w]==P[w.translate(flip)] for w in P) and maximum<=F(1,2) and len(ties)>=2;nonempty+=1
  else:assert P=={'':F(1)}
  Zs.append(Z)
 assert sum(Zs,F())==1;world=next(w for w in blind if w['world']==decision['world']);answer=next(a for a in answers if a['world']==decision['world']);LL=[prod((F(*r['conditional'][OBS.index(obs)]) for obs in world['heldout']),start=F(1)) for r in table];joint=sum((post[h]*LL[h] for h in range(8)),F());uniform=sum(LL,F())/8;frozen=prod((Zs[OBS.index(obs)] for obs in world['heldout']),start=F(1));assert score==encode(dict(world=world['world'],n=decision['n'],candidate_heldout_likelihoods=LL,bayesian_joint_prediction=joint,uniform_joint_prediction=uniform,exact_joint_gain_ratio=joint/uniform,frozen_marginal_product_forecast=frozen));assert joint/uniform<=4;improved[decision['n']]+=int(joint>uniform);graded.append(dict(world=world['world'],n=decision['n'],joint_gain_ratio=joint/uniform,oracle_joint_prediction=LL[answer['base_profile']*2+answer['key']],improved_uniform=joint>uniform));assert time.perf_counter()-T<=300
assert terms==9240 and nonempty==504;s=load(R/'producer_summary.json');assert s['answers_not_read'] and s['no_word_accuracy_claim'] and s['parameters_and_training_posteriors_unchanged'];pred=dict(all120_candidate_kernels_540_mixtures_exact_and_normalized=True,all504_nonempty_alias_word_caps_empty_unique_joint_gain_bound_valid=True,at_least10of12_n64_joint_forecasts_improve_uniform=improved[64]>=10,operational_300seconds_peak512MiB=s['operational_300seconds_peak512MiB']);summary=dict(predictions=pred,joint_evaluation_pass=all(pred.values()),candidate_word_terms=terms,word_mixtures=36,output_bins=540,nonempty_ambiguity_checks=504,heldout_outputs=768,improved_uniform_worlds=improved,max_joint_gain_ratio=[4,1],single_nonempty_word_posterior_cap=[1,2],producer_seconds=s['seconds'],producer_memory=s['memory'],resumed_prefix_count=reg['resume_prefix_count'],original_E321_cap_failure_preserved=True,no_original_word_accuracy_or_native_claim=True);dump(R/'graded_predictions.json',encode(graded));dump(R/'summary.json',summary);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',**summary,independent_raw_forward_no_view_word_source_producer_import=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(summary)
