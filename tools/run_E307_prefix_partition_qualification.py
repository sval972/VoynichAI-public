from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import log
from collections import defaultdict
from datetime import datetime,timezone
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E295_forward_reference import evidence,source_tables,source_probability
from tools.E307_control_spec import CASES
from tools.E282_process_memory import memory
from src.statistics.one_marker_rule_partition import OneMarkerRulePartition
T=time.perf_counter();R=Path('results/E307/v1');reg=load('data/metadata/E307_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E307_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
f=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests',pattern='test_one_marker_rule_partition.py'));dump(R/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==8
records=[];wordchecks=partchecks=0
for case in CASES:
 c=case['channel'];wc=case['word_counts'];raw=case['observation'];d=OneMarkerRulePartition(wc,c['units'],c['bound'],c['rules'],c['weights'],c['background']);a=d.analyze(raw);ref=evidence(raw,wc,F(1,10),c);A,table=source_tables(wc,F(1,10));part=defaultdict(F);pc=0
 for n in range(1,c['bound']+1):
  for chars in product(A,repeat=n):
   w=''.join(chars);mask=tuple(i for i,(s,u) in enumerate(c['rules']) if w.startswith(s));part[n,mask]+=source_probability(w,table);pc+=1
 assert d.partitions.keys()==part.keys();perr=max(abs(d.partitions[k]-float(v)) for k,v in part.items());assert perr<=1e-12 and a['supported']==ref['supported'];prob=abs(a['evidence']-float(ref['evidence']));le=abs(log(a['evidence'])-(log(ref['evidence'].numerator)-log(ref['evidence'].denominator))) if ref['supported'] else 0.;me=abs(a['chosen_literals']-float(ref['chosen_literals']))
 for key in ('chosen_rules','chosen_background'):
  assert len(a[key])==len(ref[key]);me=max(me,*[abs(x-float(y)) for x,y in zip(a[key],ref[key])],0.)
 for key in ('length_posterior','context_counts'):
  assert a[key].keys()==ref[key].keys()
  for k,v in ref[key].items():me=max(me,abs(a[key][k]-float(v)))
 assert max(prob,le,me)<=1e-10
 if a['supported']:
  assert abs(sum(a['length_posterior'].values())-1)<=1e-9
  actions=sum(a['chosen_rules'])+sum(a['chosen_background'])+a['chosen_literals'];assert abs(actions-sum(a['context_counts'].values()))<=1e-9
  consumed=a['chosen_literals']+sum(len(s)*v for (s,u),v in zip(c['rules'],a['chosen_rules']))+sum((j%c['bound']+1)*v for j,v in enumerate(a['chosen_background']));assert abs(consumed-sum(n*v for n,v in a['length_posterior'].items()))<=1e-9
 records.append(dict(index=case['index'],analysis=a,partitions=d.partitions,partition_words=pc,exact_original_terms=ref['word_checks'],maximum_partition_error=perr,absolute_probability_error=prob,absolute_log_error=le,maximum_moment_error=me,prefix_trie_nodes=len(d.children)));wordchecks+=ref['word_checks'];partchecks+=pc
 if time.perf_counter()-T>300:raise RuntimeError('registered qualification worker cap')
assert len(records)==64 and wordchecks==462 and partchecks==480;savegz(R/'qualification_records.jsonl.gz',encode(records));elapsed=time.perf_counter()-T;mem=memory();pred=dict(all64_probability_and_moment_vectors_within_frozen_limits=True,all480_partition_words_EOS_normalization_conservation=True,all8_fixtures_and_positive_underflow_refusal=True,operational_300seconds_1GiB=elapsed<=300 and mem['peak_working_set_bytes']<2**30)
dump(R/'summary.json',dict(cases=64,exact_original_terms=wordchecks,partition_original_terms=partchecks,maximum_partition_error=max(r['maximum_partition_error'] for r in records),maximum_probability_error=max(r['absolute_probability_error'] for r in records),maximum_log_error=max(r['absolute_log_error'] for r in records),maximum_moment_error=max(r['maximum_moment_error'] for r in records),predictions=pred,joint_reference_qualification_pass=all(pred.values()),seconds=elapsed,memory=mem,no_corpus_or_word_mode=True,approximate_reference_not_certified_global_error=True));print(load(R/'summary.json'))
