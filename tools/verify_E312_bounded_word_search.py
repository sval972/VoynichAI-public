from pathlib import Path
from fractions import Fraction as F
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E295_control_spec import SOURCES,CHANNELS,COMPARISONS
from tools.E312_word_search_certificate_audit import SourceReference,audit_search
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E312/v1');reg=load('data/metadata/E312_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert check_guard('E312_bounded_word_search_qualification_v1')['worker_returncode']==0 and load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E312_preregistration.json');assert load(R/'fixtures.json')==dict(tests=16,failures=0,errors=0,pass_=True)
f=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests',pattern='test_E312_search_certificate.py'));assert f.wasSuccessful() and f.testsRun==4
records=readgz(R/'case_records.jsonl.gz');assert len(records)==692 and records==readgz(R/'case_progress.jsonl.gz');refs={si:SourceReference(wc) for si,wc in enumerate(SOURCES)};terms=paths=bounds=scores=0
for index,(r,(si,ci,obs)) in enumerate(zip(records,COMPARISONS)):
 assert (r['index'],r['source'],r['channel'],r['observation'])==(index,si,ci,obs) and r['analysis']['complete'];v=audit_search(SOURCES[si],CHANNELS[ci],obs,r['analysis'],refs[si],True);assert r['audit']==v;terms+=v['exact_original_terms'];paths+=v['labelled_paths'];bounds+=v['prefix_bound_checks'];scores+=v['scored_word_checks'];assert time.perf_counter()-T<900
assert terms==70048;limits=readgz(R/'limit_certificates.jsonl.gz');assert len(limits)==2
for si,r in enumerate(limits):
 assert r['source']==si and r['observation']=='xx' and not r['analysis']['complete'];c=dict(units=('x',),bound=2,rules=(),weights=(),background=F(1,1000));v=audit_search(SOURCES[si],c,'xx',r['analysis'],refs[si],True);assert v==r['audit']
s=load(R/'summary.json');pred=dict(all692_complete_word_modes_support_and_jointmasses_exact=True,all_complete_and_two_incomplete_prefix_cover_certificates_exact=True,all16_fixtures_and_two_limit_frontiers_pass=True,operational_300seconds_1GiB=s['seconds']<=300 and s['memory']['peak_working_set_bytes']<2**30);assert s['predictions']==pred and s['joint_qualification_pass']==all(pred.values()) and (s['labelled_paths'],s['prefix_bound_checks'],s['scored_word_checks'])==(paths,bounds,scores);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_qualification_pass=all(pred.values()),cases=692,exact_original_terms=terms,labelled_paths=paths,prefix_bound_checks=bounds,scored_word_checks=scores,scientific_fixtures=16,deliberate_limits=2,independent_no_search_max_or_source_producer_import=True,all_source_prefix_tree_coverage_and_exact_bounds_verified=True,no_evidence_posterior_or_native_claim=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
