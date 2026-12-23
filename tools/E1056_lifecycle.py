import sys,os,json,subprocess
from pathlib import Path
from tools import E1056_io as io
def public(a):
 return{k:a[k]for k in ['P0','P1','prediction_pass','complete_common_ledgers_identical','source_identity_after','page_or_attachment_body_views','attachment_retrieval_API_calls','network_source_requests','whole_native_library_operations','same_source_not_independent_document']}|dict(named_entry_count=None if a['projection']is None else a['projection']['named_entry_count'],zero_named_entries=None if a['projection']is None else a['projection']['zero_named_entries'])
def render(a):
 raw=('E1056 exact cached PDF embedded-file directory metadata only.\n'+json.dumps(public(a),sort_keys=True,separators=(',',':'))+'\nNo names/page/body display, attachment extraction, algorithm identity or E1053 recovery.\n').encode('ascii');assert len(raw)<=2048;return raw
def exact_return(r,raw):
 assert type(r)is dict and type(r.get('exit_code'))is int and r['exit_code']==0 and r.get('session_id')is None and type(r.get('output'))is str and r['output'].encode('ascii')==raw;return True
def freeze():
 q=io.read('data/metadata/E1056_qualification.json');assert q['status']=='PASS';io.guard('OP_E1056_qualification_v1');c=io.read(io.BASE+'/qualification_controller_terminal.json');assert c['returncode']==0 and not c['timeout']and c['child_ended']
 for p,h in q['bindings'].items():assert io.sha(p)==h
 reg=io.read(io.REG)
 for p,h in reg['bindings'].items():assert io.sha(p)==h
 io.after(io.read(io.SPEC));assert not io.local(io.BASE+'/run').exists();io.write(io.BASE+'/actual_config.json',dict(problem=io.read(io.SPEC)))
 installed=io.read('data/metadata/E1056_dependency_installation.json');local_only={**reg['local_input_hash_bindings'],**installed['files']};paths=set(reg['bindings'])|{io.REG}|set(q['bindings'])|{io.BASE+'/actual_config.json','data/metadata/E1056_qualification.json','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E1053_partial_preservation.py','tools/E1053_io.py','tools/E1054_io.py','tools/E1047_lifecycle.py','tools/project_stream_hash_OP.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py'}
 for folder,pattern in [('tools','*E1056*'),('data/metadata','E1056*'),('experiments','E1056*'),('results/E1056','*'),('logs','E1056*'),('logs/storage_resume_2026_10_03','OP_E1056*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo']and'freeze_v1'not in p.name)
 wheel=io.read('data/metadata/E1056_dependency_wheel.json');paths.add(wheel['path']);assert not(set(paths)&set(local_only));io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},local_input_hash_bindings=local_only,runtime_files=io.runtime(),runtime_version=sys.version,active_B='tools/E1056_directory_B_v2.py',original_high_level_API_and_probe_preserved=True,source_parses=0,new_page_views=0,local_ignored_environment_not_clone_promised=True));print('E1056 qualified two-engine metadata code/input/runtime frozen; no source parse.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1056_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==io.runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),release_commit=commit,freeze_SHA256=io.sha(io.FREEZE)));print('E1056 committed release verified; cached catalog metadata role permitted, no page/payload/network.')
def prepare():
 io.verify();io.guard('OP_E1056_final_v1');ct=io.read(io.BASE+'/actual_controller_terminal.json');assert ct['returncode']==0 and not ct['timeout']and ct['child_ended'];a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after']
 for p,h in a['bindings'].items():assert io.sha(p)==h
 raw=render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1056 once-only count/status aggregate prepared; names/source body not displayed.')
def record():
 io.verify();io.guard('OP_E1056_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=2048 and io.sha(i['path'])==i['SHA256'];assert exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(root+'/intent.json'),original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1056 exact complete original count/status aggregate verified.')
