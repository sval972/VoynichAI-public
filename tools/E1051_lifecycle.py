import sys,os,json,subprocess
from tools import E1051_io as io
from tools.E1013_lifecycle import runtime
def public(a):return {k:a[k] for k in ['P0','P1','inherited_claims','new_claims','total_claims','new_display_instances_checked','old_files_copied_byte_identical','old_claim_table_prefix_exact','selected_context_constraints_pass','local_links_checked','no_new_empirical_experiment_or_figure','no_corpus_raw_source_coordinate_pixel_or_holdout_reads','same_agent_not_external_scholarly_review']}
def render(a):
 raw=('E1051 retrospective internal v0.20 selected-claim/context/preservation audit; no new empirical experiment.\n'+json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\nUnsubmitted/unpublished; no language/key/meaning/native admission.\n').encode('ascii')
 if not 0<len(raw)<=4096:raise ValueError('whole aggregate cap; no rerender')
 return raw
def exact_return(v,raw):
 if type(v)is not dict or type(v.get('exit_code'))is not int or v['exit_code']!=0 or type(v.get('output'))is not str or v['output'].encode('ascii')!=raw:raise ValueError('exact whole original return')
 return True
def freeze():
 for name,tag in [('qualification','OP_E1051_qualification_v1'),('release_qualification','OP_E1051_release_qualification_v1')]:
  q=io.read('data/metadata/E1051_'+name+'.json');assert q['status']=='PASS';io.guard(tag)
  for p,h in q['bindings'].items():assert io.sha(p)==h
 assert not io.local(io.PAPER).exists() and not io.local(io.BASE+'/claims.json').exists();paths=set(io.read(io.REG)['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E1013_lifecycle.py','tools/E1013_io.py','tools/E1011_git_batches.py','tools/run_with_storage_base_guard_v6_tree.py','tools/E1010_process_tree_v2.py','data/metadata/E1010_tree_cleanup_qualification_v2.json','tools/E1044_context_A.py','tools/E1044_context_B.py'}
 for e in io.read('data/metadata/E1051_context_inputs.json')['inputs']:assert io.sha(e['path'])==e['SHA256'];paths.add(e['path'])
 for folder,pattern in [('tools','*E1051*'),('data/metadata','E1051*'),('experiments','E1051*'),('logs/storage_resume_2026_10_03','OP_E1051*'),('results/E1051','*')]:
  paths.update(p.relative_to(io.R).as_posix() for p in(io.R/folder).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'] and not p.name.startswith('OP_E1051_freeze_v1'))
 io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1051_freeze_v1',bindings={p:io.sha(p) for p in sorted(paths)},runtime_files=runtime(),runtime_version=sys.version,config_paths=[io.REG,'data/metadata/E1051_context_inputs.json'],actual_paper_built=False));print('E1051 qualified code/selected metadata/template/config/runtime frozen; paper not built.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1051_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1051 committed qualified release passed; build/audit permit issued.')
def prepare():
 io.permit();io.guard('OP_E1051_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['all_owned_children_ended']
 for p,h in a['bindings'].items():assert io.sha(p)==h
 raw=render(a);io.local(io.BASE+'/reading').mkdir(exist_ok=False);path=io.BASE+'/reading/common_ascii.txt';io.local(path).open('xb').write(raw);io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),path=path,SHA256=io.sha(path),bytes=len(raw),once=True,authored_audit_aggregate_only=True));print('E1051 whole authored audit aggregate prepared; no source or paper body display.')
def record():
 io.permit();io.guard('OP_E1051_reading_prepare_v1');i=io.read(io.BASE+'/reading/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=4096 and io.sha(i['path'])==i['SHA256'];exact_return(io.read(io.BASE+'/reading/original_tool_return.json'),raw);io.write(io.BASE+'/reading/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(io.BASE+'/reading/intent.json'),original_tool_return_SHA256=io.sha(io.BASE+'/reading/original_tool_return.json'),whole_exact_bytes_received=True));print('E1051 original authored audit aggregate consumed COMPLETE once.')
def close():
 from tools.E1051_finish import close as finish
 finish()
