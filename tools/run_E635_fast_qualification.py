from pathlib import Path
import sys,time,gzip,json,collections,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
from src.statistics.boolean_support_table_smt2_decision import decide_boolean_tables
p=load('data/metadata/E635_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E635/v1/QUAL');out.mkdir(parents=True,exist_ok=False);(out/'decision_batches').mkdir();dump(out/'runtime_provenance.json',inspect_pinned_runtime());start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_boolean_support_table_smt2_decision'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==16
batch=[];paths=[];counts=collections.Counter();n=0
def flush():
    if not batch:return
    path=out/'decision_batches'/('batch_'+str(len(paths)).zfill(4)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(processed=n,counts=dict(counts),seconds=time.monotonic()-start));print(dict(processed=n,counts=dict(counts)),flush=True)
with gzip.open('results/E618/v1/cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        if time.monotonic()-start>=1200 or Path(p['stop_marker_cases']).exists():break
        c=json.loads(line);r=decide_boolean_tables(**c['spec']);batch.append(dict(case_id=c['case_id'],result=r));counts[r['status']]+=1;n+=1
        if len(batch)>=1000:flush()
flush();assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<104857600;dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if n==69792 else 'CENSORED',processed=n,counts=dict(counts),decision_batches=paths,fixtures=16,seconds=time.monotonic()-start,no_native_tables=True,no_teacher_file_parsed=True))
