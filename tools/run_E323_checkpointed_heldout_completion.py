from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import prod
import sys,time,platform
sys.path.insert(0,str(Path.cwd()))
sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E320_hidden_key_reference import OBS,KEYS,PROFILES
from tools.research_checkpoint_helpers import check_guard
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.exact_bounded_word_mode import ExactBoundedWordMode
from src.statistics.literal_map_output_view import LiteralMapOutputView
T=time.perf_counter();R=Path('results/E323/v1');reg=load('data/metadata/E323_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E323_preregistration.json')));table=load('results/E320/v1/candidate_table.json');decisions=load('results/E320/v1/training_decisions.json');blind=load('results/E320/v1/blind_input.json');kernels=[]
for hi,r in enumerate(table):
 view=LiteralMapOutputView('ab',r['literal_map']);units,rules=view.canonical_channel(('x','y'),());d=ExactBoundedWordMode(UnicodeEOSWordSource(r['word_counts'],2,F(1,10)),units,2,background=F(1,5));bins=[]
 for oi,obs in enumerate(OBS):
  rows={}
  for n in range(2*len(obs)+1):
   for letters in product('ab',repeat=n):
    word=''.join(letters);rows[word]=d._word_prior(word)*d._conditional_word_probability(word,view.canonicalize(obs))/F(*r['normalizer'])
  assert sum(rows.values(),F())==F(*r['conditional'][oi]);bins.append(rows)
 kernels.append(bins)
savegz(R/'candidate_word_kernels.jsonl.gz',encode([dict(candidate=i,bins=v) for i,v in enumerate(kernels)]));resumed=readgz('results/E321/v1/mixture_progress.jsonl.gz');assert len(resumed)==reg['resume_prefix_count'];mixtures=[];scores=[];flip=str.maketrans('ab','ba')
for index,decision in enumerate(decisions):
 posterior=[F(*p) for p in decision['posterior']];bins=[]
 if index<len(resumed):
  before=resumed[index];assert (before['world'],before['n'])==(decision['world'],decision['n']);bins=[dict(b,predictive_evidence=F(*b['predictive_evidence'])) for b in before['bins']]
 else:
  for oi,obs in enumerate(OBS):
   words=kernels[0][oi];rows={w:sum((posterior[h]*kernels[h][oi][w] for h in range(8)),F()) for w in words};Z=sum(rows.values(),F());P={w:p/Z for w,p in rows.items()};maximum=max(P.values());ties=sorted(w for w,p in P.items() if p==maximum);pairs={}
   for w,p in P.items():pairs.setdefault(tuple(sorted({w,w.translate(flip)})),F());pairs[tuple(sorted({w,w.translate(flip)}))]+=p
   if obs:assert all(P[w]==P[w.translate(flip)] for w in P) and maximum<=F(1,2) and len(ties)>=2
   else:assert P=={'':F(1)}
   bins.append(dict(observation=obs,predictive_evidence=Z,word_posterior=P,mode=ties[0],mode_ties=ties,word_posterior_max=maximum,wordpairs=[dict(words=pair,posterior=p) for pair,p in sorted(pairs.items())],wordpair_posterior_max=max(pairs.values())))
 assert sum(b['predictive_evidence'] for b in bins)==1;world=next(w for w in blind if w['world']==decision['world']);heldout=world['heldout'];assert len(heldout)==64;LL=[prod((F(*r['conditional'][OBS.index(obs)]) for obs in heldout),start=F(1)) for r in table];joint=sum((posterior[h]*LL[h] for h in range(8)),F());uniform=sum(LL,F())/8;frozen=prod((bins[OBS.index(obs)]['predictive_evidence'] for obs in heldout),start=F(1));assert joint/uniform<=4;scores.append(dict(world=world['world'],n=decision['n'],candidate_heldout_likelihoods=LL,bayesian_joint_prediction=joint,uniform_joint_prediction=uniform,exact_joint_gain_ratio=joint/uniform,frozen_marginal_product_forecast=frozen));mixtures.append(dict(world=world['world'],n=decision['n'],bins=bins))
 if index>=len(resumed):savegz(R/'mixture_progress.jsonl.gz',encode(mixtures));dump(R/'progress.json',dict(trainposteriors=index+1,total=36,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
savegz(R/'word_mixture_records.jsonl.gz',encode(mixtures));dump(R/'heldout_predictions.json',encode(scores));elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(status='complete_ungraded',mixtures=36,output_bins=540,heldout_outputs=768,seconds=elapsed,memory=mem,operational_300seconds_peak512MiB=elapsed<=300 and mem['peak_working_set_bytes']<512*2**20,answers_not_read=True,resumed_prefix_count=len(resumed),original_E321_cap_failure_not_rewritten=True,no_word_accuracy_claim=True,parameters_and_training_posteriors_unchanged=True));print('36 exactword mixtures and heldoutjoint forecasts frozen')
