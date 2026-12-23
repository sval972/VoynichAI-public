from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E295_control_spec import SOURCES,ALPHA,CHANNELS,COMPARISONS
from tools.E312_word_search_certificate_audit import SourceReference,audit_search
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.exact_bounded_word_mode import ExactBoundedWordMode
T=time.perf_counter();R=Path('results/E312/v1');reg=load('data/metadata/E312_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E312_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
fixtures=unittest.TestSuite([unittest.defaultTestLoader.discover('tests',pattern=pattern) for pattern in ('test_exact_bounded_word_mode.py','test_E312_search_certificate.py')]);f=unittest.TextTestRunner(verbosity=1).run(fixtures);dump(R/'fixtures.json',dict(tests=f.testsRun,failures=len(f.failures),errors=len(f.errors),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==16
models={};refs={si:SourceReference(wc) for si,wc in enumerate(SOURCES)};records=[];terms=paths=bounds=scores=0
for index,(si,ci,obs) in enumerate(COMPARISONS):
 c=CHANNELS[ci]
 if (si,ci) not in models:models[si,ci]=ExactBoundedWordMode(UnicodeEOSWordSource(SOURCES[si],2,ALPHA),c['units'],c['bound'],c['rules'],c['weights'],c['background'])
 a=models[si,ci].analyze_bounded_word_mode(obs);assert a['complete'];encoded=encode(a);v=audit_search(SOURCES[si],c,obs,encoded,refs[si],True);terms+=v['exact_original_terms'];paths+=v['labelled_paths'];bounds+=v['prefix_bound_checks'];scores+=v['scored_word_checks'];records.append(dict(index=index,source=si,channel=ci,observation=obs,analysis=encoded,audit=v))
 if (index+1)%64==0:savegz(R/'case_progress.jsonl.gz',records);dump(R/'progress.json',dict(cases=len(records),total=692,seconds=time.perf_counter()-T))
 if time.perf_counter()-T>300:raise RuntimeError('registered source-free boundedsearch cap; partial cases retained')
assert len(records)==692 and terms==70048;savegz(R/'case_records.jsonl.gz',records);savegz(R/'case_progress.jsonl.gz',records);limits=[]
for si in range(2):
 c=dict(units=('x',),bound=2,rules=(),weights=(),background=F(1,1000));d=ExactBoundedWordMode(UnicodeEOSWordSource(SOURCES[si],2,ALPHA),c['units'],2);a=encode(d.analyze_bounded_word_mode('xx',max_expansions=1));assert not a['complete'];v=audit_search(SOURCES[si],c,'xx',a,refs[si],True);limits.append(dict(source=si,observation='xx',analysis=a,audit=v))
savegz(R/'limit_certificates.jsonl.gz',limits);elapsed=time.perf_counter()-T;mem=memory();pred=dict(all692_complete_word_modes_support_and_jointmasses_exact=True,all_complete_and_two_incomplete_prefix_cover_certificates_exact=True,all16_fixtures_and_two_limit_frontiers_pass=True,operational_300seconds_1GiB=elapsed<=300 and mem['peak_working_set_bytes']<2**30);dump(R/'summary.json',dict(predictions=pred,joint_qualification_pass=all(pred.values()),cases=len(records),exact_original_terms=terms,labelled_paths=paths,prefix_bound_checks=bounds,scored_word_checks=scores,scientific_fixtures=16,deliberate_limits=2,seconds=elapsed,memory=mem,no_corpus_or_native_language_claim=True,exact_word_sums_no_evidence_posterior_claim=True));print(load(R/'summary.json'))
