import sys,os,json,subprocess
from tools import E1043_io as io
from tools.E1017_runtime import runtime
def public(a):
 p=a['projection'];view=None if p is None else {k:v for k,v in p.items() if k not in ['window','prediction_pass']}
 return dict(P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],complete_ledgers_identical=a['complete_ledgers_identical'],assessment=a.get('assessment'),projection=view,frame=a['frame'])
def render(a):
 raw=('E1043 proposed unit uncertainty documentary assessment; one semantic observer.\n'+json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\nSource assertions are not annotation/physical/native truth; no data or linked page admission.\n').encode('ascii')
 if not 0<len(raw)<=4096:raise ValueError('whole aggregate cap; no rerender')
 return raw
def exact_return(v,raw):
 if type(v)is not dict or type(v.get('exit_code'))is not int or v['exit_code']!=0 or type(v.get('output'))is not str or v['output'].encode('ascii')!=raw:raise ValueError('exact whole original return required')
 return True
def freeze():
 for name,tag in [('qualification','OP_E1043_qualification_v1'),('release_qualification','OP_E1043_release_qualification_v1')]:
  q=io.read('data/metadata/E1043_'+name+'.json');assert q['status']=='PASS';io.guard(tag)
  for p,h in q['bindings'].items():assert io.sha(p)==h
 io.original();io.write(io.BASE+'/actual_config.json',io.config());paths=set(io.read(io.REG)['bindings'])|{io.REG,'data/metadata/E1043_capture_code.js.txt','tools/E896_common.py','tools/E991_ledger_io.py','tools/E844_io.py','tools/E843_io.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E1017_runtime.py','tools/E1012_runtime_v2.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','data/metadata/E1010_tree_cleanup_qualification_v2.json','data/metadata/E1026_no_body_preservation_note.json','data/metadata/E1032_no_body_preservation_note.json','data/metadata/E1043_bounded_exact_query_review.json'}
 for folder,pattern in [('tools','*E1043*'),('data/metadata','E1043*'),('experiments','E1043*'),('logs/storage_resume_2026_10_03','OP_E1043*'),('results/E1043','*')]:
  paths.update(p.relative_to(io.R).as_posix() for p in (io.R/folder).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'] and not p.name.startswith('OP_E1043_freeze_v1'))
 io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1043_freeze_v1',bindings={p:io.sha(p) for p in sorted(paths)},runtime_files=runtime(),runtime_version=sys.version,actual_family_run=False));print('E1043 qualified code/config/input/runtime frozen before actual measurements.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1043_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1043 committed qualified release passed; launch permit issued.')
def prepare():
 io.source();io.guard('OP_E1043_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['all_owned_children_ended']
 for p,h in a['bindings'].items():assert io.sha(p)==h
 raw=render(a);io.local(io.BASE+'/reading').mkdir(exist_ok=False);path=io.BASE+'/reading/common_ascii.txt';io.local(path).open('xb').write(raw);io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),path=path,SHA256=io.sha(path),bytes=len(raw),once=True,aggregate_only=True));print('E1043 whole authored aggregate prepared; raw sources closed.')
def record():
 io.source();io.guard('OP_E1043_reading_prepare_v1');i=io.read(io.BASE+'/reading/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=4096 and io.sha(i['path'])==i['SHA256'];exact_return(io.read(io.BASE+'/reading/original_tool_return.json'),raw);io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),original_tool_return_SHA256=io.sha(io.BASE+'/reading/original_tool_return.json'),whole_exact_bytes_received=True,aggregate_only=True));print('E1043 original aggregate return COMPLETE.')
