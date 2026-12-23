from pathlib import Path
from fractions import Fraction as F
from itertools import product
from datetime import datetime,timezone
import sys,time,platform,unittest,importlib.util
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E295_control_spec import SOURCES,ALPHA,CHANNELS,COMPARISONS
from tools.E295_forward_reference import matched_paths
from tools.E312_word_search_certificate_audit import SourceReference
from tools.E314_writing_bound_certificate_audit import audit_writing_search
from tools.E314_first_event_proof import actual_first_event
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.exact_writing_bound_word_mode import ExactWritingBoundWordMode as Mode
T=time.perf_counter();R=Path('results/E314/v1');reg=load('data/metadata/E314_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E314_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
spec=importlib.util.spec_from_file_location('E314_core_fixtures',Path('tests/test_exact_bounded_word_mode.py'));core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core);core.Mode=Mode;fixtures=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(core),unittest.defaultTestLoader.discover('tests',pattern='test_E314_writing_bound.py')]);f=unittest.TextTestRunner(verbosity=1).run(fixtures);dump(R/'fixtures.json',dict(tests=f.testsRun,failures=len(f.failures),errors=len(f.errors),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==24
old=readgz('results/E312/v1/case_records.jsonl.gz');models={};refs={si:SourceReference(wc) for si,wc in enumerate(SOURCES)};records=[];proofs=[];terms=paths=prefixchecks=modebounds=0
for index,((si,ci,obs),before) in enumerate(zip(COMPARISONS,old)):
 c=CHANNELS[ci];ref=refs[si];N=c['bound']*len(obs)
 if (si,ci) not in models:models[si,ci]=Mode(UnicodeEOSWordSource(SOURCES[si],2,ALPHA),c['units'],c['bound'],c['rules'],c['weights'],c['background'])
 d=models[si,ci];d._ensure_kernels(N);bounded=[tuple(max(d.maxima[k][g][0] for k in range(t+1)) for g in range(len(d.group_representatives))) for t in range(N+1)];cache={};rows=[];bounds={}
 for n in range(N+1):
  for chars in product(ref.A,repeat=n):
   word=''.join(chars);pm,ctx=ref.prefix(word);ub=d._writing_bound(word,ctx,pm,N,obs,bounded,cache);sourceub=pm*ref.bounded(ref.groups[ctx],N-len(word));assert 0<=ub<=sourceub;bounds[word]=ub;pi=ref.prior(word);forward=matched_paths(word,obs,c['units'],c['bound'],c['rules'],c['background'],c['weights']);q=forward['mass'];first=actual_first_event(word,obs,c);assert first is None or q<=first<=1;rows.append(dict(word=word,writing_bound=ub,source_bound=sourceub,source_prior=pi,channel_probability=q,actual_first_matching_event=first,joint_mass=pi*q));terms+=1;paths+=forward['paths']
 for row in rows:
  word=row['word']
  for k in range(len(word)+1):
   pre=word[:k];assert row['joint_mass']<=bounds[pre];prefixchecks+=1
   if pre and obs:assert row['actual_first_matching_event']<=d._first_action_upper(pre,len(word),obs)
 a=encode(d.analyze_bounded_word_mode(obs));assert a['complete'] and a['mode']==before['analysis']['mode'] and a['winning_joint_mass']==before['analysis']['winning_joint_mass'];v=audit_writing_search(SOURCES[si],c,obs,a,ref,True);modebounds+=v['prefix_bound_checks'];records.append(dict(index=index,source=si,channel=ci,observation=obs,analysis=a,audit=v));proofs.append(dict(index=index,rows=encode(rows)))
 if (index+1)%64==0:savegz(R/'case_progress.jsonl.gz',records);savegz(R/'proof_progress.jsonl.gz',proofs);dump(R/'progress.json',dict(cases=len(records),total=692,proof_rows=terms,seconds=time.perf_counter()-T))
 if time.perf_counter()-T>300:raise RuntimeError('registered writingbound qualification cap; partial results retained')
assert len(records)==692 and terms==70048;savegz(R/'case_records.jsonl.gz',records);savegz(R/'case_progress.jsonl.gz',records);savegz(R/'proof_records.jsonl.gz',proofs);limits=[]
for si in range(2):
 c=dict(units=('x',),bound=2,rules=(),weights=(),background=F(1,1000));d=Mode(UnicodeEOSWordSource(SOURCES[si],2,ALPHA),c['units'],2);a=encode(d.analyze_bounded_word_mode('xx',max_expansions=1));assert not a['complete'];v=audit_writing_search(SOURCES[si],c,'xx',a,refs[si],True);limits.append(dict(source=si,analysis=a,audit=v))
savegz(R/'limit_certificates.jsonl.gz',limits);elapsed=time.perf_counter()-T;mem=memory();pred=dict(all692_exact_global_modes_match_frozen_E312=True,all70048_proofs_prefix_inequalities_bounds_and_certificates_valid=True,all24_fixtures_and_two_limit_frontiers_pass=True,operational_300seconds_1GiB=elapsed<=300 and mem['peak_working_set_bytes']<2**30);dump(R/'summary.json',dict(predictions=pred,joint_qualification_pass=all(pred.values()),cases=692,exact_original_terms=terms,labelled_paths=paths,original_prefix_joint_bound_checks=prefixchecks,search_prefix_bound_checks=modebounds,scientific_fixtures=24,deliberate_limits=2,seconds=elapsed,memory=mem,no_corpus_or_native_language_claim=True,no_evidence_posterior_or_confidence_claim=True));print(load(R/'summary.json'))
