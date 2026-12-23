from pathlib import Path
import sys,os,subprocess,json
from tools import E1054_io as io
def freeze():
 q=io.read('data/metadata/E1054_qualification.json');assert q['status']=='PASS';io.guard('OP_E1054_qualification_v1')
 for p,h in q['bindings'].items():assert io.sha(p)==h
 for p,h in io.read(io.REG)['bindings'].items():assert io.sha(p)==h
 io.write(io.BASE+'/actual_config.json',dict(owned=False,root=io.BASE+'/run',spec=io.read(io.SPEC),modes=dict(A='normal',B='normal')))
 paths=set(q['bindings'])|{io.BASE+'/actual_config.json','data/metadata/E1054_qualification.json','tools/E896_common.py','tools/E844_io.py','tools/E1053_partial_preservation.py','tools/E1053_io.py','tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v6_tree.py','tools/E1047_lifecycle.py'}
 for folder,pattern in [('tools','*E1054*'),('data/metadata','E1054*'),('experiments','E1054*'),('reports','*E1054*'),('results/E1054','*'),('logs/storage_resume_2026_10_03','OP_E1054*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo']and'freeze_v1'not in p.name)
 io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,source_inputs=0,native_inputs=0,actual_started=False))
 print('E1054 qualified source-free code/config/runtime frozen.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1054_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==io.runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),release_commit=commit,freeze_SHA256=io.sha(io.FREEZE)));print('E1054 release committed; fixed constructed-law run permitted.')
def actual():
 from tools.E1054_driver import run
 io.verify();io.guard('OP_E1054_launch_gate_v1');out=run(io.BASE+'/actual_config.json');assert out['P0']=='PASS_SCOPED_PROVENANCE';io.write(io.BASE+'/independent_audit.json',out);print('E1054 full independently compared population-law audit completed; summary not displayed.')
def public(a):
 p=a['projection'];return dict(P0=a['P0'],P1=a['P1'],primary=a['prediction_pass'],secondary=a['secondary_prediction_pass'],counts=p['counts'],min_delta=p['min_delta'],max_delta=p['max_delta'],primary_delta=p['primary_witness']['delta'],primary_TV=p['primary_witness']['TV'],complete_ledgers_identical=p['complete_ledgers_identical'],source_inputs=0,native_inputs=0)
def prepare():
 io.verify();io.guard('OP_E1054_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']
 for p,h in a['bindings'].items():assert io.sha(p)==h
 raw=('E1054 exact constructed independent-word position mixtures.\n'+json.dumps(public(a),sort_keys=True,separators=(',',':'))+'\nPopulation identities only; no Voynich law, generator completion, sample test or decipherment.\n').encode('ascii');assert len(raw)<=io.read(io.SPEC)['aggregate_cap'];root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1054 once-only small authored aggregate prepared.')
def record():
 io.guard('OP_E1054_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();ret=io.read(root+'/original_tool_return.json');assert len(raw)==i['bytes']and io.sha(i['path'])==i['SHA256']and ret['exit_code']==0 and ret.get('session_id')is None and ret['output'].encode('ascii')==raw
 io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(root+'/intent.json'),original_tool_return_SHA256=io.sha(root+'/original_tool_return.json'),exact_complete_original=True));print('E1054 complete aggregate return verified.')
