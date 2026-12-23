from pathlib import Path
import sys,ast,subprocess,hashlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1007_io as io
from tools.E1007_report import render
from tools.E1007_view import render as view
from tools.E1007_metadata_A import project
from tools.E1007_owned_packets import pair
from tools.E991_ledger_io import Writer,equal_complete
for p in [io.FREEZE,io.BASE+'/actual_config.json',io.BASE+'/raw',io.BASE+'/tool_intent.json',io.BASE+'/launch_permit.json',io.BASE+'/source_run',io.BASE+'/run']:assert not io.local(p).exists()
root=io.BASE+'/qualification/gates_report';io.local(root).mkdir(parents=True,exist_ok=False);ps,pins=pair(root+'/source');p,rows=project(ps,pins);assert len(view(p))<=4096 and 'owned/a.txt'not in view(p)
for value in [True,False,None]:assert all(x in render(dict(prediction_pass=value))for x in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
tree=ast.parse(io.local('tools/E1007_request.py').read_bytes());fun=next(n for n in tree.body if getattr(n,'name',None)=='acquire_all');loops=[n for n in fun.body if isinstance(n,ast.For)];assert len(loops)==1 and ast.dump(loops[0].iter)==ast.dump(ast.parse('range(2)',mode='eval').body)
probes=[]
for name,cmd in [('actual_entry',[sys.executable,'-B','-X','utf8',str(R/'tools/E1007_request.py')]),('source_gate',[sys.executable,'-B','-X','utf8','-c','from tools.E1007_io import verify_source;verify_source()'])]:
 with io.local(root+'/'+name+'.stdout').open('xb')as stdout,io.local(root+'/'+name+'.stderr').open('xb')as stderr:
  child=subprocess.Popen(cmd,cwd=R,stdout=stdout,stderr=stderr);code=child.wait(timeout=10)
 assert code!=0;probes.append(dict(name=name,returncode=code,child_ended=True))
 for path in [io.FREEZE,io.BASE+'/raw',io.BASE+'/tool_intent.json',io.BASE+'/launch_permit.json',io.BASE+'/source_run',io.BASE+'/run']:assert not io.local(path).exists()
# Exercise full gzip CRC/EOF independently of hash mismatch guards.
files=[];receipts=[]
for role in ['A','B']:
 path=io.local(root+'/'+role+'.jsonl.gz');w=Writer(path,1024)
 for row in [{'owned':1},{'owned':2}]:w.add(row)
 files.append(path);receipts.append(w.receipt())
assert equal_complete(*files,*receipts,1024)
crc_files=[];crc_receipts=[]
for n,path in enumerate(files):
 raw=bytearray(path.read_bytes());raw[-8]^=1;target=io.local(root+'/crc_'+str(n)+'.jsonl.gz');target.open('xb').write(raw);r=copy.deepcopy(receipts[n]);r['compressed_SHA256']=hashlib.sha256(raw).hexdigest();crc_files.append(target);crc_receipts.append(r)
assert not equal_complete(*crc_files,*crc_receipts,1024)
trunc_files=[];trunc_receipts=[]
for n,path in enumerate(files):
 raw=path.read_bytes()[:-1];target=io.local(root+'/truncated_'+str(n)+'.jsonl.gz');target.open('xb').write(raw);r=copy.deepcopy(receipts[n]);r['compressed_SHA256']=hashlib.sha256(raw).hexdigest();r['compressed_bytes']=len(raw);trunc_files.append(target);trunc_receipts.append(r)
assert not equal_complete(*trunc_files,*trunc_receipts,1024)
paths=['tools/E1007_request.py','tools/E1007_source_controller.py','tools/E1007_io.py','tools/E1007_report.py','tools/E1007_view.py','tools/E991_ledger_io.py','tools/qualify_E1007_gates_report_OP.py']
io.write(io.BASE+'/gates_report_qualification.json',dict(utc=io.now(),status='PASS',probes=probes,exact_two_slot_collector=True,aggregate_under_4096_no_member_names=True,five_plain_language_parts=True,gzip_CRC_and_EOF_refusal=True,no_actual_source=True,bindings={p:io.sha(p)for p in paths}));print('E1007 gates, report, full-ledger CRC/EOF checks PASS.')
