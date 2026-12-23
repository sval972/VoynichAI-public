from pathlib import Path
import sys,ast,hashlib,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1003_io as io
for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/tool_intent.json',io.BASE+'/raw',io.BASE+'/actual_config.json',io.BASE+'/run']:assert not io.local(p).exists()
old_sha=io.read(io.BASE+'/transport_qualification_v3.json')['bindings']['tools/E1003_io.py'];current=io.local('tools/E1003_io.py').read_bytes();cut=current.index(b'def verify_source():');prefix=current[:cut];candidates=[prefix[:len(prefix)-n]for n in range(4)if n==0 or prefix[-n:].strip()==b''];matches=[p for p in candidates if hashlib.sha256(p).hexdigest()==old_sha];assert len(matches)==1;old=matches[0]
before=ast.parse(old);after=ast.parse(current);assert [ast.dump(n)for n in before.body]==[ast.dump(n)for n in after.body[:-1]]and isinstance(after.body[-1],ast.FunctionDef)and after.body[-1].name=='verify_source'
archive=io.BASE+'/prebuild/qualified_io_prefix_recovery';io.local(archive).mkdir(parents=True,exist_ok=False);path=archive+'/E1003_io_qualified_before_extension.py';io.local(path).open('xb').write(old)
root=io.BASE+'/qualification/gates';io.local(root).mkdir(parents=True,exist_ok=False);probes=[]
commands=[('actual_source_entry',[sys.executable,'-B','-X','utf8',str(R/'tools/E1003_request.py')]),('completed_source_gate',[sys.executable,'-B','-X','utf8','-c','from tools.E1003_io import verify_source;verify_source()'])]
for name,cmd in commands:
 with io.local(root+'/'+name+'.stdout').open('xb')as stdout,io.local(root+'/'+name+'.stderr').open('xb')as stderr:
  p=subprocess.Popen(cmd,cwd=R,stdout=stdout,stderr=stderr);code=p.wait(timeout=10)
 assert code!=0
 probes.append(dict(name=name,returncode=code,child_ended=True,stdout_SHA256=io.sha(root+'/'+name+'.stdout'),stderr_SHA256=io.sha(root+'/'+name+'.stderr')))
 for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/tool_intent.json',io.BASE+'/raw',io.BASE+'/actual_config.json',io.BASE+'/run']:assert not io.local(p).exists()
io.write(io.BASE+'/gates_qualification.json',dict(utc=io.now(),status='PASS',probes=probes,all_owned_children_ended=True,no_source_marker_or_request_intent_or_raw_root_created=True,existing_qualified_IO_module_only_extended_by_new_function=True,old_qualified_IO_SHA256=old_sha,exact_old_prefix_recovered_by_hash_not_claimed_original_archive=True,recovered_path=path,recovered_SHA256=io.sha(path),current_IO_SHA256=io.sha('tools/E1003_io.py'),no_transport_requalification_claim_for_changed_old_functions=True,bindings={p:io.sha(p)for p in ['tools/E1003_io.py','tools/E1003_request.py','tools/qualify_E1003_gates_OP.py']}));print('E1003 missing-freeze source gates reject before any source marker; exact qualified old IO prefix recovered by hash, append-only extension checked.')
