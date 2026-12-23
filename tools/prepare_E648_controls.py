from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','preparation_method_freeze']:verify_bindings(load('data/metadata/E648_'+n+'.json')['bindings'])
check_guard('E648_INDEPENDENT_LOOP_QUALIFICATION_AUDIT');assert load('results/E648/v1/QUALIFICATION/independent_loop_audit.json')['all_complete']
models={r['case_id']:r['spec'] for r in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};rows=[]
for path in load('results/E644/v1/BLIND/summary.json')['case_paths']:
    d,=read(path);cid=d['case_id'];assert d['compilation']['status']=='COMPLETE';rows.append(dict(case_id=cid,spec=models[cid],groups=[[r['bindings'] for r in g['rows']] for g in d['compilation']['tables']]))
assert len(rows)==32 and {r['case_id'] for r in rows}==set(models);rows.sort(key=lambda r:r['case_id']);out=Path('results/E648/v1/INPUT');out.mkdir(exist_ok=False);savegz(out/'models_and_complete_factors_without_answers.jsonl.gz',rows);dump(out/'summary.json',dict(status='PREPARED',cases=32,fields=['case_id','spec','groups'],no_teacher_lengths_keys_words_or_old_answers=True,original_factors_reused_without_recompilation=True));print(dict(status='PREPARED_CONTROLS',cases=32))
