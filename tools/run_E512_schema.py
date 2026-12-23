from pathlib import Path
import sys,subprocess,hashlib
from collections import Counter
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.conllu_schema_probe import inspect_line
p=load('data/metadata/E512_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E512/v1');o.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_conllu_schema_probe'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 10 tests' in q.stderr;cases=[]
for c in load('results/E511/v1/cases.json'):
 assert c['folder']['role']=='PRIOR_TRAIN';i=c['case'];head=[]
 with Path(c['body']['raw_path']).open('rb') as f:
  for _ in range(24):
   line=f.readline()
   if not line:break
   head.append(line)
 body=b''.join(head);r=dict(case=i,source=c['body']['raw_path'],source_sha256=c['body']['sha256'],role='PRIOR_TRAIN',head_bytes_read=len(body),status='NOT_READY')
 try:
  assert len(body)<=16384;texts=[b.decode('utf8') for b in head];target=o/f'case_{i}_head.txt';target.write_bytes(body);observations=[dict(line_ordinal=j+1,**inspect_line(text)) for j,text in enumerate(texts)];records=[z for z in observations if z['kind']=='RECORD'];r.update(status='READY_SCHEMA_HEAD',head_path=target.as_posix(),head_sha256=hashlib.sha256(body).hexdigest(),lines=len(head),observations=observations,record_rows=len(records),column_counts=dict(Counter(z['columns'] for z in records)),id_kinds=dict(Counter(z['id_kind'] for z in records)),raw_text_comments=sum(t.startswith('# text =') for t in texts),full_surface_parser_not_certified=True)
 except Exception as e:r['error']=dict(type=type(e).__name__,message=str(e))
 cases.append(r);print({k:r.get(k) for k in ['case','status','lines','record_rows','column_counts','id_kinds','raw_text_comments']},flush=True)
dump(o/'cases.json',cases);ready=[c for c in cases if c['status']=='READY_SCHEMA_HEAD'];recordrows=[r for c in ready for r in c['observations'] if r['kind']=='RECORD'];dump(o/'summary.json',dict(status='pass_execution',files=8,ready_heads=len(ready),head_bytes_read=sum(c['head_bytes_read'] for c in cases),head_lines=sum(c.get('lines',0) for c in ready),record_rows=len(recordrows),all_observed_records_ten_columns=all(z['ten_columns'] for z in recordrows),no_record_heads=sum(c['record_rows']==0 for c in ready),protected_values=0,no_context_features_or_model=True));dump(o/'exposure_log.json',dict(TRAIN_head_source_files=8,TRAIN_head_bytes_read=sum(c['head_bytes_read'] for c in cases),TRAIN_head_lines_materialized=sum(c.get('lines',0) for c in ready),full_file_body_text_materializations=0,PRIOR_VAL_values=0,PRIOR_FINAL_values=0,native_values=0,global_lookup_values=0,TRAIN_exploration_not_validation=True))
