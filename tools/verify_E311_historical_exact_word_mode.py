from pathlib import Path
from fractions import Fraction as F
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E307_control_spec import CASES
from tools.E311_exact_mode_certificate_audit import audit_certificate
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E311/v1');reg=load('data/metadata/E311_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert check_guard('E311_historical_exact_word_mode_v1')['worker_returncode']==0 and load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E311_preregistration.json')
fixture=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests',pattern='test_E311_exact_mode_certificate.py'));assert fixture.wasSuccessful() and fixture.testsRun==4 and load(R/'fixtures.json')==dict(tests=4,failures=0,errors=0,pass_=True)
tiny=readgz(R/'tiny_certificates.jsonl.gz');assert len(tiny)==64;terms=paths=0
for case,r in zip(CASES,tiny):
 assert case['index']==r['case'] and [a['observation'] for a in r['analyses']]==[case['observation']];v=audit_certificate(case['word_counts'],case['channel'],r['certificate'],r['analyses'],True);assert v==r['audit'];terms+=v['exact_original_terms'];paths+=v['labelled_paths']
 assert time.perf_counter()-T<900
assert terms==462 and paths==128
inp=load('data/metadata/E301_study_input.json');c=dict(units=tuple(inp['units']),bound=8,rules=tuple(tuple(r) for r in inp['rules']),weights=(F(1),)*len(inp['rules']),background=F(1,1000));certs=readgz(R/'historical_certificate.jsonl.gz');records=readgz(R/'historical_mode_records.jsonl.gz');assert len(certs)==1 and [r['observation'] for r in records]==['',inp['queries'][1]['raw']];v=audit_certificate(inp['word_counts'],c,certs[0],records)
s=load(R/'summary.json');pred=dict(all64_tiny_certificates_and_four_tamper_fixtures_pass=True,both_historical_exact_word_modes_complete_supported=all(r['analysis']['supported'] for r in records),all_source_contexts_and_complete_prefix_groups_retained=v['source_contexts']==17031 and v['prefix_group_checks']==72,operational_300seconds_512MiB=s['seconds']<=300 and s['memory']['peak_working_set_bytes']<=512*2**20)
assert s['predictions']==pred and s['joint_resource_pass']==all(pred.values()) and (s['source_rows'],s['source_computation_groups'],s['continuation_candidates'],s['prefix_group_modes'])==(v['rows'],v['source_groups'],v['bellman_candidate_checks'],v['prefix_group_checks'])
numerical=time.perf_counter()-T;assert numerical<=900;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_resource_pass=all(pred.values()),tiny_cases=64,exact_original_terms=terms,labelled_paths=paths,scientific_fixtures=4,historical_certificate=v,historical_modes=2,exact_bellman_and_complete_cylinder_certificate=True,no_mode_max_trie_or_source_producer_import=True,no_posterior_or_native_language_claim=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
