import sys,os,json,subprocess,hashlib,fractions,decimal,bisect
from tools import E1050_io as io
def runtime():
 from tools.E1039_lifecycle import runtime as base
 paths={r['path']for r in base()}|{m.__file__.replace('\\','/')for m in [fractions,decimal,bisect]};return [dict(path=p,sha256=hashlib.sha256(open(p,'rb').read()).hexdigest())for p in sorted(paths)]
def public(a):return {k:a[k]for k in ['P0','P1','prediction_pass','secondary_prediction_pass','projection','complete_ledgers_identical','inputs_identity_after','physical_or_native_reference_admission']}
def render(a):
 raw=('E1050 saved TRAIN label/serialized-rank design only.\n'+json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\nSource ordinal is serialization, not authenticated acquisition chronology.\nDesign aliasing is not a physical cause, native unit or decipherment.\n').encode('ascii');assert 0<len(raw)<=4096;return raw
def exact_return(v,raw):
 if type(v)is not dict or type(v.get('exit_code'))is not int or v['exit_code']!=0 or type(v.get('output'))is not str or v['output'].encode('ascii')!=raw:raise ValueError('exact whole original return required')
 return True
def freeze():
 q=io.read('data/metadata/E1050_qualification.json');assert q['status']=='PASS';io.guard('OP_E1050_qualification_v1')
 for p,h in q['bindings'].items():assert io.sha(p)==h
 io.original();io.after(io.read(io.SPEC));assert not io.local(io.BASE+'/run').exists();io.write(io.BASE+'/actual_config.json',dict(problem=io.read(io.SPEC)))
 deps=['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E991_ledger_io.py','tools/E1039_container.py','tools/E1039_writer.py','tools/E1039_io.py','tools/E1039_lifecycle.py','tools/E1049_io.py','tools/E1048_io.py','tools/E1047_io.py','tools/E1045_io.py','tools/E1013_lifecycle.py','tools/E1013_io.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','data/metadata/E1010_tree_cleanup_qualification_v2.json']
 paths=set(io.read(io.REG)['bindings'])|{io.REG}|set(deps)|set(q['bindings'])|{'tools/E1049_model_A.py','tools/E1049_model_B.py'}
 for folder,pattern in [('tools','*E1050*'),('data/metadata','E1050*'),('experiments','E1050*'),('logs/storage_resume_2026_10_03','OP_E1050*'),('results/E1050','*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo']and not p.name.startswith('OP_E1050_freeze_v1'))
 io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1050_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=runtime(),runtime_version=sys.version,actual_source_rank_runs=0));print('E1050 qualified code/config/input/role/runtime frozen before source rank derivation.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1050_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1050 committed release verified; TRAIN serialized-rank design diagnostic permit issued.')
def prepare():
 io.inputs();io.guard('OP_E1050_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['inputs_identity_after']
 for p,h in a['bindings'].items():assert io.sha(p)==h
 raw=render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);path=root+'/common_ascii.txt';io.local(path).open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=path,bytes=len(raw),SHA256=io.sha(path),once=True));print('E1050 whole authored aggregate prepared; no source record display.')
def record():
 io.inputs();io.guard('OP_E1050_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=4096 and io.sha(i['path'])==i['SHA256'];exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(root+'/intent.json'),original_tool_return_SHA256=io.sha(root+'/original_tool_return.json'),whole_exact_bytes_received=True));print('E1050 whole original aggregate COMPLETE once.')
def close():
 from tools.E1050_finish import close as finish
 finish()
