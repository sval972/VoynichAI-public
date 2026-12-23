"""Preparation may read old case envelopes; fresh search gets stripped rows only."""
from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E626_independent_literals import read
for n in ['preregistration','schema_amendment_v2']:verify_bindings(load('data/metadata/E638_'+n+'.json')['bindings'])
p=load('data/metadata/E638_preregistration.json');cases={c['case_id']:c for c in read('results/E634/v1/cases_without_answers.jsonl.gz')};answerfree=[]
for cid in p['case_ids']:
    c=cases[cid];old,=read(c['source_table_path']);t=old['tables'];assert t['status']=='COMPLETE' and not t['original_capacity_impossible'] and len(t['tables'])==c['sample_groups'] and all(g['status']=='COMPLETE' for g in t['tables']);row=dict(c);row['groups']=[[r['bindings'] for r in g['rows']] for g in t['tables']];answerfree.append(row)
out=Path('results/E638/v2');out.mkdir(parents=True,exist_ok=False);path=out/'cases_without_answers.jsonl.gz';savegz(path,answerfree);dump(out/'preparation.json',dict(status='READY',cases=len(answerfree),preparation_only_reads_old_case_envelopes=True,fresh_worker_separate=True,no_old_answers_or_teacher_in_emitted_pack=True));paths=[q.as_posix() for q in out.iterdir() if q.is_file()];freeze=Path('data/metadata/E638_input_freeze_v2.json');assert not freeze.exists();dump(freeze,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths},before_fresh_search=True))
