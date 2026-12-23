from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E307_control_spec import CASES
from tools.E282_process_memory import memory
from tools.E311_exact_mode_certificate_audit import audit_certificate
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.exact_one_marker_word_mode import ExactOneMarkerWordMode
T=time.perf_counter();R=Path('results/E311/v1');reg=load('data/metadata/E311_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E311_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
def pack(d):
 return dict(alphabet=list(d.alphabet),tokens=list(d.probabilities.token_columns),rows=d.probabilities.rows,contexts=[dict(context=ctx,row=rid,group=d.context_groups[ctx]) for ctx,rid in d.probabilities.context_rows.items()],representatives=d.group_representatives,maxima=d.maxima,group_modes=[dict(length=n,mask=mask,mass=p,word=w) for (n,mask),(p,w) in sorted(d.group_modes.items())])
fixture=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests',pattern='test_E311_exact_mode_certificate.py'));dump(R/'fixtures.json',dict(tests=fixture.testsRun,failures=len(fixture.failures),errors=len(fixture.errors),pass_=fixture.wasSuccessful()));assert fixture.wasSuccessful() and fixture.testsRun==4
tiny=[];old=readgz('results/E310/v1/mode_records.jsonl.gz')
for case,oldr in zip(CASES,old):
 c=case['channel'];d=ExactOneMarkerWordMode(UnicodeEOSWordSource(case['word_counts'],2,F(1,10)),c['units'],c['bound'],c['rules'],c['weights'],c['background']);a=d.analyze_word_mode(case['observation']);assert encode(a)==oldr['analysis'];cert=encode(pack(d));analyses=[dict(observation=case['observation'],analysis=encode(a))];audit=audit_certificate(case['word_counts'],c,cert,analyses,True);tiny.append(dict(case=case['index'],certificate=cert,analyses=analyses,audit=audit))
savegz(R/'tiny_certificates.jsonl.gz',tiny);dump(R/'progress.json',dict(phase='TINY_COMPLETE',cases=64,seconds=time.perf_counter()-T))
inp=load('data/metadata/E301_study_input.json');c=dict(units=tuple(inp['units']),bound=8,rules=tuple(tuple(r) for r in inp['rules']),weights=(F(1),)*len(inp['rules']),background=F(1,1000));source=UnicodeEOSWordSource(inp['word_counts'],2,F(1,10));assert encode(source.model_counts())==inp['source_snapshot'];start=time.perf_counter();d=ExactOneMarkerWordMode(source,c['units'],c['bound'],c['rules'],c['weights'],c['background']);constructor=time.perf_counter()-start;cert=encode(pack(d));savegz(R/'historical_certificate.jsonl.gz',[cert]);dump(R/'progress.json',dict(phase='HISTORICAL_KERNELS_SAVED',constructor_seconds=constructor,seconds=time.perf_counter()-T,source_groups=len(d.group_representatives)))
records=[]
for obs in ('',inp['queries'][1]['raw']):
 start=time.perf_counter();a=d.analyze_word_mode(obs);records.append(dict(observation=obs,analysis=encode(a),seconds=time.perf_counter()-start));savegz(R/'historical_mode_records.jsonl.gz',records)
elapsed=time.perf_counter()-T;mem=memory();pred=dict(all64_tiny_certificates_and_four_tamper_fixtures_pass=True,both_historical_exact_word_modes_complete_supported=all(r['analysis']['supported'] for r in records),all_source_contexts_and_complete_prefix_groups_retained=len(d.context_groups)==17031 and len(d.group_modes)==72,operational_300seconds_512MiB=elapsed<=300 and mem['peak_working_set_bytes']<=512*2**20)
dump(R/'summary.json',dict(predictions=pred,joint_resource_pass=all(pred.values()),historical_cases=len(records),source_alphabet=len(d.alphabet),source_contexts=len(d.context_groups),source_rows=len(d.probabilities.rows),source_computation_groups=len(d.group_representatives),continuation_candidates=d.continuation_candidates,prefix_group_modes=len(d.group_modes),constructor_seconds=constructor,seconds=elapsed,memory=mem,exact_arithmetic=True,no_evidence_posterior_or_native_language_claim=True));print(load(R/'summary.json'))
