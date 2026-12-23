from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1009_io as io
from tools.E1009_selection_receipt import verify
io.guard('OP_E1009_process_qualification_v1');good=[];bad=[]
def case(name):
 a=io.read(io.BASE+'/qualification/process/'+name+'_audit.json');rs=[io.read(io.read(actor['result'])['ledger']['receipt'])for actor in a['actors']];assert verify(a['projection'],rs)['status']=='PASS';good.append(name);return a['projection'],rs
p,rs=case('positive');case('empty')
for name,edit in [('wrong_digest',lambda p,r:p.update(selected_logical_SHA256='0'*64)),('countbool',lambda p,r:p.update(selected_pair_count=True)),('countwrong',lambda p,r:p.update(selected_pair_count=7)),('permission',lambda p,r:p.update(payload_read_permission='OPEN')),('role',lambda p,r:p.update(role='TRAIN')),('A_receipt',lambda p,r:r[0].update(decoded_SHA256='0'*64)),('B_receipt',lambda p,r:r[1].update(rows=7)),('partial_receipt',lambda p,r:r[0].update(status='PARTIAL'))]:
 a=copy.deepcopy(p);b=copy.deepcopy(rs);edit(a,b)
 try:verify(a,b)
 except(ValueError,TypeError,KeyError):pass
 else:raise AssertionError(name)
 bad.append(name)
paths=['tools/E1009_selection_receipt.py','tools/qualify_E1009_selection_receipt_OP.py'];io.write(io.BASE+'/selection_receipt_qualification.json',dict(utc=io.now(),status='PASS',cases=good,refusals=bad,no_actual_source_keys_read=True,bindings={p:io.sha(p)for p in paths}));print('E1009 declaration-to-full-selection receipt linkage PASS.')
