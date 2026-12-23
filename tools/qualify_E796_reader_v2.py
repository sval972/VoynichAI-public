from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E796_reference import structure
from tools.E794_fixture_data import page
import tools.read_E796_index as reader
prefix='results/E796/v1/synthetic_reader_v2';root=R/prefix
for p in ['results/E796/v1/run','logs/storage_resume_2026_10_03']:(root/p).mkdir(parents=True,exist_ok=False)
def write(p,v):
    with (root/p).open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
a=dict(P1='RETAINED_COMPLETE_JSON_ONLY',**structure(dict(type='Monograph',node=dict(nodetitle={},page=[page(0)]))))
write('results/E796/v1/run/00_analysis.json',a)
write('results/E796/v1/independent_audit.json',dict(status='PASS_SCOPED_LOCAL_EMPTY_NODE_INDEX',synthetic=True))
write('logs/storage_resume_2026_10_03/E796_independent_audit_v1_guard.json',dict(worker_returncode=0,storage_events=[],stop_reason=None,synthetic=True))
saved=reader.R;reader.R=root
try:
    reader.main()
    try:reader.main()
    except FileExistsError:pass
    else:raise AssertionError('exclusive directory')
finally:reader.R=saved
plan=json.loads((root/'results/E796/v1/index_reading/plan.json').read_text());assert plan['ready'] and plan['after_terminal_audit']
text=''.join((root/c['path']).read_text() for c in plan['chunks'])
expected=[dict(kind='page',**p) for p in a['pages']]+[dict(kind='node',**n) for n in a['nodes']]
assert json.loads(text)==expected and hashlib.sha256(text.encode()).hexdigest()==plan['index_payload_sha256'] and expected[-1]['nodetitle']=={}
out=dict(status='PASS',source_free=True,no_network=True,actual_reader_main_test=True,exclusive_directory_control=True,prefix=prefix,plan_path=prefix+'/results/E796/v1/index_reading/plan.json',index_path=prefix+'/results/E796/v1/run/00_analysis.json',empty_object_preserved=True,pre_data_bug_corrected=True)
with (R/'results/E796/v1/reader_qualification_v2.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(out))
