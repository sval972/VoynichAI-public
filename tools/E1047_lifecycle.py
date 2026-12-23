import sys,os,json,hashlib,subprocess
from tools import E1047_io as io
def runtime():
 from tools.E1039_lifecycle import runtime as base
 import _json,json.encoder,json.decoder,json.scanner
 paths={f['path']for f in base()}
 for m in [json,json.encoder,json.decoder,json.scanner,_json]:
  file=getattr(m,'__file__',None)
  if file is not None:paths.add(file.replace('\\','/'))
 return [dict(path=p,sha256=hashlib.sha256(open(p,'rb').read()).hexdigest())for p in sorted(paths)]
def public(a):
 p=a['projection'];return dict(P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],complete_ledgers_identical=a['complete_ledgers_identical'],assessment=a.get('assessment'),source_frame=None if p is None else{k:v for k,v in p.items()if k not in ['source_text','quoted_ascii']},semantic_observers=a.get('semantic_observers'))
def render(a):
 raw=('E1047 exact cached companion prose/source assertions only.\n'+json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\nOne semantic observer; no corpus/physical/native truth, classifier rescue or linked access.\n').encode('ascii');assert 0<len(raw)<=4096;return raw
def exact_return(v,raw):
 if type(v)is not dict or type(v.get('exit_code'))is not int or v['exit_code']!=0 or type(v.get('output'))is not str or v['output'].encode('ascii')!=raw:raise ValueError('exact whole original aggregate required')
 return True
def freeze():
 q=io.read('data/metadata/E1047_qualification.json');assert q['status']=='PASS';io.guard('OP_E1047_qualification_v1')
 for p,h in q['bindings'].items():assert io.sha(p)==h
 io.original();io.after(io.read(io.SPEC));assert not io.local(io.BASE+'/run').exists();io.write(io.BASE+'/actual_config.json',dict(problem=io.read(io.SPEC)));paths=set(io.read(io.REG)['bindings'])|{io.REG}
 dependencies=['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E991_ledger_io.py','tools/E1045_io.py','tools/E1039_lifecycle.py','tools/E1039_io.py','tools/E1013_lifecycle.py','tools/E1013_io.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','data/metadata/E1010_tree_cleanup_qualification_v2.json'];paths.update(dependencies)
 for folder,pattern in [('tools','*E1047*'),('data/metadata','E1047*'),('experiments','E1047*'),('logs/storage_resume_2026_10_03','OP_E1047*'),('results/E1047','*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo']and not p.name.startswith('OP_E1047_freeze_v1'))
 io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1047_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=runtime(),runtime_version=sys.version,actual_source_guard_or_decodes=0));print('E1047 code/config/flat inputs/role/runtime frozen before source example guard or decoding.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1047_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1047 committed release verified; cached companion prose guard/decode permit issued.')
def prepare():
 io.inputs();io.guard('OP_E1047_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']
 for p,h in a['bindings'].items():assert io.sha(p)==h
 raw=render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);path=root+'/common_ascii.txt';io.local(path).open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=path,bytes=len(raw),SHA256=io.sha(path),once=True));print('E1047 whole authored aggregate prepared; source prose not redisplayed.')
def record():
 io.inputs();io.guard('OP_E1047_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=4096 and io.sha(i['path'])==i['SHA256'];exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(root+'/intent.json'),original_tool_return_SHA256=io.sha(root+'/original_tool_return.json'),whole_exact_bytes_received=True));print('E1047 whole original aggregate COMPLETE once.')
def close():
 from tools.E1047_finish import close as finish
 finish()
