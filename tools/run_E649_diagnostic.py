from pathlib import Path
import sys,time,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.frozen_length_trace_diagnostic import diagnose,aggregate
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E649_'+n+'.json')['bindings'])
p=load('data/metadata/E649_preregistration.json');out=Path('results/E649/v1');out.mkdir(parents=True,exist_ok=False);(out/'cases').mkdir()
stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_frozen_length_trace_diagnostic'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==12
models={c['case_id']:c['spec'] for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')}
truth={c['case_id']:c for c in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')}
old=load('results/E644/v1/BLIND/audited_case_answers.json');assisted=load('results/E644/v1/ASSISTED/audited_case_answers.json')
cases=[];paths=[];start=time.monotonic()
for path in load('results/E648/v1/CONTROLS_V2/summary.json')['case_paths']:
    if time.monotonic()-start>=p['phase_seconds'] or Path(p['stop_marker']).exists():break
    c,=read(path);cid=c['case_id'];t=truth[cid]
    d=diagnose(models[cid]['unit_inventory'],t['actual_key'],t['intended_words'],c['result'])
    d.update(case_id=cid,view=t['view'],style=t['style'],k=t['k'],
             old_blind_status=old[cid]['status'],oracle_length_status=assisted[cid]['status'])
    target=out/'cases'/(cid+'.json');dump(target,d);paths.append(target.as_posix());cases.append(d)
    assert sum(q.stat().st_size for q in out.rglob('*') if q.is_file())<p['max_artifact_bytes']
summary=aggregate(cases);summary.update(status='COMPLETE_EXECUTION' if len(cases)==32 else 'CENSORED',case_paths=paths,fixtures=12,seconds=time.monotonic()-start,retrospective=True,no_search_or_new_native_evidence=True)
dump(out/'summary.json',summary);print({k:v for k,v in summary.items() if k not in ['case_paths','stage_counts']})
