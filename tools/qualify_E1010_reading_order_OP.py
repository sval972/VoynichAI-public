from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as real
from tools import E1010_reading as reading
root=real.BASE+'/qualification/reading_order';real.local(root).mkdir(parents=True,exist_ok=False);a=real.read(real.BASE+'/qualification/process/positive_audit.json');events=[]
class Denied(ValueError):pass
class OwnedIO:
 BASE=root+'/owned_replay'
 def __init__(self):self.allowed={'OP_E1010_final_v1'};self.created=[]
 def verify_inputs(self):events.append('OWNED_INPUT_GATE_ONLY')
 def guard(self,tag):
  events.append(tag)
  if tag not in self.allowed:raise Denied('Owned dependency absent: '+tag)
  return dict(worker_returncode=0,owned_fixture_not_actual_guard=True)
 def read(self,path):return a if path==self.BASE+'/independent_audit.json'else real.read(path)
 def local(self,path):return real.local(path)
 def sha(self,path):return real.sha(path)
 def now(self):return real.now()
 def write(self,path,v):self.created.append(path);return real.write(path,v)
fake=OwnedIO();original=reading.io;reading.io=fake
try:
 try:reading.prepare(1)
 except Denied:pass
 else:raise AssertionError('Document phase must wait for original aggregate receipt')
 assert not real.local(fake.BASE+'/reading').exists()and events[-1]=='OP_E1010_reading0_return_v1'
 reading.prepare(0);fake.allowed.add('OP_E1010_reading0_prepare_v1')
 r0=fake.BASE+'/reading/0';intent=real.read(r0+'/intent.json');raw=real.local(intent['path']).read_bytes();real.write(r0+'/original_tool_return.json',dict(exit_code=0,output=raw.decode('ascii'),owned_fixture_not_actual_tool_call=True));reading.record(0)
 # A receipt file alone is insufficient without its completed stage dependency.
 try:reading.prepare(1)
 except Denied:pass
 else:raise AssertionError('Missing aggregate stage guard must deny document preparation')
 fake.allowed.add('OP_E1010_reading0_return_v1');reading.prepare(1);fake.allowed.add('OP_E1010_reading1_prepare_v1')
 r1=fake.BASE+'/reading/1';intent=real.read(r1+'/intent.json');raw=real.local(intent['path']).read_bytes();assert raw==b'Owned full document\n';real.write(r1+'/original_tool_return.json',dict(exit_code=0,output=raw.decode('ascii'),owned_fixture_not_actual_tool_call=True))
 fake.allowed.remove('OP_E1010_reading0_return_v1')
 try:reading.record(1)
 except Denied:pass
 else:raise AssertionError('Document return requires still-valid aggregate dependency')
 assert not real.local(r1+'/return.json').exists();fake.allowed.add('OP_E1010_reading0_return_v1');reading.record(1)
 assert real.read(r0+'/return.json')['status']==real.read(r1+'/return.json')['status']=='COMPLETE'
finally:reading.io=original
assert not real.local(real.BASE+'/reading').exists();paths=['tools/E1010_reading.py','tools/qualify_E1010_reading_order_OP.py'];real.write(real.BASE+'/reading_order_qualification.json',dict(utc=real.now(),status='PASS',kind='OWNED_IO_DEPENDENCY_REPLAY_NOT_ACTUAL_TOOL_CALL_OR_SOURCE',guard_events=events,document_denied_until_completed_original_aggregate=True,document_return_denied_when_dependency_missing=True,owned_exact_ordered_pair_completed=True,no_actual_source_or_real_reading_receipts=True,bindings={p:real.sha(p)for p in paths}));print('E1010 owned original-view ordering/dependency replay PASS; actual reading folder remains absent.')
