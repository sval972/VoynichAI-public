from pathlib import Path
from fractions import Fraction as F
from itertools import product
from datetime import datetime,timezone
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E307_control_spec import CASES
from tools.E295_forward_reference import source_tables,source_probability,matched_paths
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.exact_one_marker_word_mode import ExactOneMarkerWordMode
T=time.perf_counter();R=Path('results/E310/v1');reg=load('data/metadata/E310_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E310_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
f=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests',pattern='test_exact_one_marker_word_mode.py'));dump(R/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==8
records=[];continuations=[];groups=[];terms=[];paths=0
for case in CASES:
 c=case['channel'];wc=case['word_counts'];raw=case['observation'];source=UnicodeEOSWordSource(wc,2,F(1,10));d=ExactOneMarkerWordMode(source,c['units'],c['bound'],c['rules'],c['weights'],c['background']);a=d.analyze_word_mode(raw);A,table=source_tables(wc,F(1,10));originals=[]
 for n in range(c['bound']*len(raw)+1):
  for chars in product(A,repeat=n):
   w=''.join(chars);pi=source_probability(w,table);forward=matched_paths(w,raw,c['units'],c['bound'],c['rules'],c['background'],c['weights']);q=forward['mass'];paths+=forward['paths'];r=dict(case=case['index'],word=w,source_prior=pi,channel_probability=q,joint_mass=pi*q);terms.append(r)
   if q:originals.append(r)
 winner=min(originals,key=lambda r:(-r['joint_mass'],r['word'])) if originals else None;assert a['supported']==bool(originals) and a['mode']==(winner['word'] if winner else None) and a['winning_joint_mass']==(winner['joint_mass'] if winner else F())
 for r in a['candidates']:
  pi=source_probability(r['word'],table);q=matched_paths(r['word'],raw,c['units'],c['bound'],c['rules'],c['background'],c['weights'])['mass'];assert (r['source_prior'],r['channel_probability'],r['joint_mass'])==(pi,q,pi*q)
 for ctx,gid in d.context_groups.items():
  for t in range(c['bound']+1):
   candidates=[]
   for chars in product(A,repeat=t):
    tail=''.join(chars);p=F(1);at=ctx
    for char in (*tail,None):p*=table[at,char];at=at[1],char
    candidates.append((p,tail))
   expected=min(candidates,key=lambda r:(-r[0],r[1]));actual=d.maxima[t][gid];assert actual==expected;continuations.append(dict(case=case['index'],context=ctx,remaining=t,mass=actual[0],tail=actual[1],group=gid))
 explicit={}
 for n in range(1,c['bound']+1):
  for chars in product(A,repeat=n):
   w=''.join(chars);mask=tuple(i for i,(s,u) in enumerate(c['rules']) if w.startswith(s));key=n,mask;pi=source_probability(w,table)
   if key not in explicit or pi>explicit[key][0] or pi==explicit[key][0] and w<explicit[key][1]:explicit[key]=pi,w
 assert d.group_modes==explicit
 groups.append(dict(case=case['index'],modes=d.group_modes,source_contexts=len(d.context_groups),computation_groups=len(d.group_representatives),continuation_candidates=d.continuation_candidates));records.append(dict(index=case['index'],analysis=a))
 if (case['index']+1)%16==0:savegz(R/'observation_progress.jsonl.gz',encode(records));dump(R/'progress.json',dict(cases=len(records),total=64,seconds=time.perf_counter()-T))
 if time.perf_counter()-T>300:raise RuntimeError('registered exactmode qualification cap')
assert len(records)==64 and len(terms)==462;savegz(R/'mode_records.jsonl.gz',encode(records));savegz(R/'source_continuation_records.jsonl.gz',encode(continuations));savegz(R/'prefix_group_modes.jsonl.gz',encode(groups));savegz(R/'exact_original_terms.jsonl.gz',encode(terms));elapsed=time.perf_counter()-T;mem=memory();pred=dict(all64_exact_global_word_modes_support_winning_mass=True,all_context_continuation_and_prefix_group_modes_exact=True,all8_fixtures_word_vs_path_underflow_source_isolation=True,operational_300seconds_1GiB=elapsed<=300 and mem['peak_working_set_bytes']<2**30)
dump(R/'summary.json',dict(cases=64,exact_original_terms=len(terms),labelled_writing_paths=paths,source_continuation_checks=len(continuations),prefix_group_mode_checks=sum(len(r['modes']) for r in groups),predictions=pred,joint_word_mode_qualification_pass=all(pred.values()),seconds=elapsed,memory=mem,exact_arithmetic=True,no_evidence_posterior_or_confidence_claim=True,no_corpus_or_unknown_language_claim=True));print(load(R/'summary.json'))
