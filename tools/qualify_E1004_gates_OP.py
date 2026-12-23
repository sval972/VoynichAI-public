from pathlib import Path
import sys,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1004_io as io
from tools.E1004_owned_packets import pair
from tools.E1004_metadata_A import project as A
from tools.E1004_metadata_B import project as B
for p in [io.FREEZE,io.BASE+'/actual_config.json',io.BASE+'/raw',io.BASE+'/tool_intent.json',io.BASE+'/launch_permit.json',io.BASE+'/source_run',io.BASE+'/run']:assert not io.local(p).exists()
root=io.BASE+'/qualification/gates';io.local(root).mkdir(parents=True,exist_ok=False);paths=pair(root+'/fresh_single_source');assert len(paths)==1 and A(paths)==B(paths)
tree=ast.parse(io.local('tools/E1004_request.py').read_bytes());f=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='acquire_all');loops=[n for n in f.body if isinstance(n,ast.For)];assert len(loops)==1 and ast.dump(loops[0].iter)==ast.dump(ast.parse('range(1)',mode='eval').body)
probes=[]
for name,cmd in [('actual_source_entry',[sys.executable,'-B','-X','utf8',str(R/'tools/E1004_request.py')]),('completed_source_gate',[sys.executable,'-B','-X','utf8','-c','from tools.E1004_io import verify_source;verify_source()'])]:
 with io.local(root+'/'+name+'.stdout').open('xb')as stdout,io.local(root+'/'+name+'.stderr').open('xb')as stderr:
  p=subprocess.Popen(cmd,cwd=R,stdout=stdout,stderr=stderr);rc=p.wait(timeout=10)
 assert rc!=0;probes.append(dict(name=name,returncode=rc,child_ended=True))
 for path in [io.FREEZE,io.BASE+'/raw',io.BASE+'/tool_intent.json',io.BASE+'/launch_permit.json',io.BASE+'/source_run',io.BASE+'/run']:assert not io.local(path).exists()
io.write(io.BASE+'/gates_qualification.json',dict(utc=io.now(),status='PASS',probes=probes,collector_exact_single_iteration=True,fresh_singleton_owned_source_metadata_agreement=True,no_actual_source_marker_or_intent_or_requests=True,all_owned_children_ended=True,bindings={p:io.sha(p)for p in ['tools/E1004_request.py','tools/E1004_source_controller.py','tools/E1004_io.py','tools/E1004_owned_packets.py','tools/qualify_E1004_gates_OP.py']}));print('E1004 exact singleton collector and missing-freeze source gates PASS; no request made.')
