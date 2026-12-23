import sys,os,json,hashlib,subprocess,fractions,decimal,bisect
from tools import E1045_io as io
def runtime():
 from tools.E1039_lifecycle import runtime as base
 paths={r['path']for r in base()}|{m.__file__.replace('\\','/')for m in [fractions,decimal,bisect]};return [dict(path=p,sha256=hashlib.sha256(open(p,'rb').read()).hexdigest())for p in sorted(paths)]
def public(a):return {k:a[k]for k in ['P0','P1','prediction_pass','secondary_prediction_pass','projection','complete_preflight_ledgers_identical','complete_feature_ledgers_identical','complete_prediction_ledgers_identical','inputs_identity_after','only_declared_TRAIN_label_control','physical_or_native_reference_admission']}
def render(a):
 raw=('E1045 fixed group-invariant provided-label TRAIN control only.\n'+json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\nProvided labels and model grid cells are not physical/native truth or a decipherment.\n').encode('ascii');assert 0<len(raw)<=4096;return raw
def exact_return(v,raw):
 if type(v)is not dict or type(v.get('exit_code'))is not int or v['exit_code']!=0 or type(v.get('output'))is not str or v['output'].encode('ascii')!=raw:raise ValueError('exact whole original return required')
 return True
def freeze():
 q=io.read('data/metadata/E1045_qualification_v2.json');assert q['status']=='PASS';io.guard('OP_E1045_qualification_v2')
 for p,h in q['bindings'].items():assert io.sha(p)==h
 io.original();io.after(io.read(io.SPEC));assert not io.local(io.BASE+'/run').exists();io.write(io.BASE+'/actual_config.json',dict(problem=io.read(io.SPEC)))
 dependencies=['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E991_ledger_io.py','tools/E1039_container.py','tools/E1039_writer.py','tools/E1039_io.py','tools/E1039_lifecycle.py','tools/E1040_data.py','tools/E1040_io.py','tools/E1040_geometry_A.py','tools/E1039_parser_A.py','tools/E1039_parser_B.py','data/metadata/E1039_input_spec.json','tools/E1013_lifecycle.py','tools/E1013_io.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','tools/check_staged_text_lint_OP.py','data/metadata/E1010_tree_cleanup_qualification_v2.json','data/metadata/E1017_original_unsupported_absences_note.json','data/metadata/E1026_no_body_preservation_note.json','data/metadata/E1032_no_body_preservation_note.json','reports/E1045_SOURCE_FREE_FEATURE_ARGUMENT.md']
 paths=set(io.read(io.REG)['bindings'])|{io.REG}|set(dependencies)|{d[k]for d in io.read(io.SPEC)['inputs'].values()for k in ['path','receipt']}
 for folder,pattern in [('tools','*E1045*'),('data/metadata','E1045*'),('experiments','E1045*'),('logs/storage_resume_2026_10_03','OP_E1045*'),('results/E1045','*')]:
  paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo']and not p.name.startswith('OP_E1045_freeze_v1'))
 io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1045_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=runtime(),runtime_version=sys.version,actual_source_geometry_runs=0));print('E1045 qualified exact model/config/input/runtime/role frozen; no actual geometry run.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1045_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit,only_declared_TRAIN_label_control=True));print('E1045 committed exact model release verified; bounded TRAIN-only model permit issued.')
def prepare():
 io.inputs();io.guard('OP_E1045_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']
 for p,h in a['bindings'].items():assert io.sha(p)==h
 raw=render(a);io.local(io.BASE+'/reading').mkdir(exist_ok=False);path=io.BASE+'/reading/common_ascii.txt';io.local(path).open('xb').write(raw);io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),path=path,SHA256=io.sha(path),bytes=len(raw),once=True,raw_source_views=0));print('E1045 authored whole model aggregate prepared; raw geometry/characters closed.')
def record():
 io.inputs();io.guard('OP_E1045_reading_prepare_v1');i=io.read(io.BASE+'/reading/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=4096 and io.sha(i['path'])==i['SHA256'];exact_return(io.read(io.BASE+'/reading/original_tool_return.json'),raw);io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),original_tool_return_SHA256=io.sha(io.BASE+'/reading/original_tool_return.json'),whole_exact_bytes_received=True,raw_source_views=0));print('E1045 original whole aggregate COMPLETE once.')
def close():
 from tools.E1045_finish import close as finish
 finish()
