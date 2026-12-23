from pathlib import Path
from datetime import datetime,timezone
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read
p=load('data/metadata/E639_preregistration.json');verify_bindings(p['bindings']);check_guard('E639_INDEPENDENT_ORACLE_QUALIFICATION');assert load('results/E639/v1/QUAL/independent_oracle_qualification.json')['all_complete'];out=Path('results/E639/v1/INPUT');out.mkdir(parents=True,exist_ok=False);(out/'cases').mkdir();cases={c['case_id']:c for c in read('results/E634/v1/cases_without_answers.jsonl.gz')};index=[];start=time.monotonic()
for cid in p['case_ids']:
    c=cases[cid];assert c['kind']=='NATIVE_ROUTE_UNION';old,=read(c['source_table_path']);t=old['tables'];assert t['status']=='COMPLETE' and not t['original_capacity_impossible'] and len(t['tables'])==c['sample_groups'] and all(g['status']=='COMPLETE' for g in t['tables']);row=dict(c);row['groups']=[[r['bindings'] for r in g['rows']] for g in t['tables']];path=out/'cases'/(cid+'.jsonl.gz');savegz(path,[row]);index.append(dict(case_id=cid,path=path.as_posix(),sha256=sha(path)));print(dict(prepared=len(index),case_id=cid),flush=True);assert time.monotonic()-start<1200
dump(out/'index.json',index);dump(out/'preparation.json',dict(status='READY',cases=len(index),preparation_reads_old_envelopes=True,fresh_worker_gets_stripped_cases_only=True,seconds=time.monotonic()-start));paths=[q.as_posix() for q in out.rglob('*') if q.is_file()]+['results/E639/v1/QUAL/independent_oracle_qualification.json'];freeze=Path('data/metadata/E639_input_freeze.json');assert not freeze.exists();dump(freeze,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths},before_fresh_search=True))
