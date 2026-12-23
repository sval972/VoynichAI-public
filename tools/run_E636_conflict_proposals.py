from pathlib import Path
import sys,time,gzip,json,io,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
from src.statistics.boolean_support_table_smt2_decision import decide_boolean_tables
p=load('data/metadata/E636_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E636/v1/PROPOSALS');out.mkdir(parents=True,exist_ok=False);(out/'decisions').mkdir();start=time.monotonic();dump(out/'runtime_provenance.json',inspect_pinned_runtime());stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(p['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==49
paths=[];counts=collections.Counter();casecounts=collections.Counter();registered=[]
with gzip.open('results/E634/v1/classes_without_answers.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        c=json.loads(line)
        if c['kind']!='NATIVE_ROUTE_UNION':continue
        registered.append(c['class_id'])
        if time.monotonic()-start>=1200 or Path(p['stop_marker']).exists():continue
        s=c['spec'];r=decide_boolean_tables(s['unit_inventory'],s['atom_alphabet'],c['groups'],max_codeword_length=s['max_codeword_length'],timeout_ms=15000,resource_limit=20000000);path=out/'decisions'/(c['class_id']+'.json');dump(path,dict(class_id=c['class_id'],representative_case_id=c['representative_case_id'],sample_groups=c['sample_groups'],members=c['members'],proposal=r,not_a_verified_negative=True,no_old_or_teacher_search_seed=True));paths.append(path.as_posix());counts[r['status']]+=1;casecounts[r['status']]+=len(c['members']);dump(out/'progress.json',dict(processed_classes=len(paths),registered_classes=16,represented_cases=sum(casecounts.values()),proposal_class_counts=dict(counts),proposal_case_counts=dict(casecounts),seconds=time.monotonic()-start));print(dict(class_id=c['class_id'],groups=c['sample_groups'],proposal=r['status'],core=r['negative_core_group_indices'],seconds=time.monotonic()-start),flush=True)
assert len(registered)==16;dump(out/'summary.json',dict(status='COMPLETE_PROPOSAL_PHASE' if len(paths)==16 else 'TIME_OR_STOP_CENSORED',registered_classes=16,registered_original_cases=32,processed_classes=len(paths),represented_cases=sum(casecounts.values()),proposal_class_counts=dict(counts),proposal_case_counts=dict(casecounts),decision_paths=paths,not_run_class_ids=[x for x in registered if x not in {Path(y).stem for y in paths}],fixtures=49,seconds=time.monotonic()-start,not_native_decoder_deployment=True,no_old_or_teacher_search_seed=True))
