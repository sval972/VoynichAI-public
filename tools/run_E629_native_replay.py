from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read
from src.statistics.finite_support_table_bitset_decision import decide_tables
p=load('data/metadata/E629_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E629_input_freeze.json')['bindings']);check_guard('E629_CONTROL_TABLE_ONLY_PREPARATION');out=Path('results/E629/v1');(out/'decisions').mkdir(exist_ok=False);start=time.monotonic();paths=[];counts=collections.Counter();halt=None
for c in read(out/'table_only_inputs.jsonl.gz'):
    if time.monotonic()-start>=600 or Path(p['stop_marker']).exists():break
    s=c['spec'];r=decide_tables(s['unit_inventory'],s['atom_alphabet'],c['groups'],max_codeword_length=s['max_codeword_length'],max_nodes=100000,max_states=100000,max_seconds=15);path=out/'decisions'/(c['model_id']+'.json');dump(path,dict(model_id=c['model_id'],result=r,no_baseline_results_or_teacher_parsed=True));paths.append(path.as_posix());counts[r['status']]+=1
    # Native negative is retained for independently confirmed interpretation.
    dump(out/'progress.json',dict(processed=len(paths),counts=dict(counts),seconds=time.monotonic()-start,halt=halt));print(dict(model=c['model_id'],status=r['status'],nodes=r['nodes'],seconds=time.monotonic()-start),flush=True)
    if halt:break
dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(paths)==16 else 'CENSORED',processed=len(paths),counts=dict(counts),decision_paths=paths,seconds=time.monotonic()-start,halt=halt));assert not halt
