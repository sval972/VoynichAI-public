from pathlib import Path
from datetime import datetime,timezone
import sys,math
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from src.imaging.ctc_prefix_beam import prefix_beam
from tests.test_ctc_prefix_beam import exact_distribution
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E149/v1');r=load('data/metadata/E149_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['code'].items():assert sha(p)==h
records=[]
for C in (2,3):
 for T in range(5):
  a=np.random.default_rng(14900+100*C+T).normal(0,1,(T,C));beam=prefix_beam(a,256);exact=exact_distribution(a);diff=max(abs(h['stored_log_probability']-exact[tuple(h['labels'])]) for h in beam['hypotheses']);best=max(exact.values());records.append(dict(C=C,T=T,beam=beam,exact=[dict(labels=list(k),log_probability=v) for k,v in sorted(exact.items())],max_log_probability_error=diff,MAP_log_gap=best-beam['stored_log_probability'],total_mass_error=abs(math.exp(beam['retained_log_mass'])-1)))
a=np.random.default_rng(15205).normal(0,1,(5,3));exact=exact_distribution(a);pruning=[]
for B in (1,2,4,8):
 beam=prefix_beam(a,B);gaps=[exact[tuple(h['labels'])]-h['stored_log_probability'] for h in beam['hypotheses']];pruning.append(dict(beam_size=B,result=beam,minimum_exact_minus_stored_log_probability=min(gaps),MAP_gap=max(exact.values())-beam['stored_log_probability']))
extremes=[]
for scale in (100,1000):
 a=scale*np.array([[1,-1,.5],[-1,1,-.5],[1,-1,.5],[-1,1,-.5]],float);beam=prefix_beam(a,256);exact=exact_distribution(a);extremes.append(dict(scale=scale,result=beam,max_log_probability_error=max(abs(h['stored_log_probability']-exact[tuple(h['labels'])]) for h in beam['hypotheses'])))
contrast=prefix_beam(np.log([[.6,.4],[.6,.4]]),8);dump(O/'exhaustive_cases.json',records);dump(O/'pruning_cases.json',pruning);dump(O/'extreme_cases.json',extremes);dump(O/'known_contrast.json',contrast);summary=dict(exhaustive_logit_cases=len(records),exact_sequence_probabilities=sum(len(z['exact']) for z in records),pruning_cases=len(pruning),extreme_cases=len(extremes),max_normal_log_error=max(z['max_log_probability_error'] for z in records),max_normal_MAP_gap=max(z['MAP_log_gap'] for z in records),max_total_mass_error=max(z['total_mass_error'] for z in records),max_extreme_log_error=max(z['max_log_probability_error'] for z in extremes),known_contrast_labels=contrast['labels'],known_contrast_probability=math.exp(contrast['stored_log_probability']));summary['primary_correctness_prediction_pass']=summary['max_normal_log_error']<1e-10 and summary['max_normal_MAP_gap']<1e-10 and summary['max_total_mass_error']<1e-10 and summary['max_extreme_log_error']<1e-8 and all(z['minimum_exact_minus_stored_log_probability']>=-1e-10 for z in pruning);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),model_fitted=False,source_data_used=False));print(summary)
