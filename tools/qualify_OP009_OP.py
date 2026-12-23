from pathlib import Path
import sys,itertools,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP009_io as io
from tools.OP009_registry_A import parse as A,combine as CA
from tools.OP009_registry_B import parse as B,combine as CB
cases=0
headers=[b'## E001',b'## E0001 title',b'## E001\ttitle',b'## E001x',b'## E00123',b'### E001',b' ## E001',b'## E01',b'## E001 ']
bodies=[b'REGISTERED',b'REGISTERED pending',b'REGISTEREDX',b'CLOSED',b'E001 CLOSED scope',b'**Status:** completed scope',b' **Status:** completed',b'unknown']
for h,b,end in itertools.product(headers,bodies,[b'\n',b'\r\n']):
 raw=h+end+end+b+end;assert A(raw,'x')==B(raw,'x');cases+=1
fixtures=[b'',b'\xef\xbb\xbf## E001\nREGISTERED\n',b'## E001\n## E002\nCLOSED\n',b'## E001\nREGISTERED\n## E001\nE001 CLOSED\n',b'```\n## E001\nREGISTERED\n```\n','\U0001f600\r\n## E001\r\n\t \r\nREGISTERED\r\n'.encode(),b'## E001\n\r\n\t\n',b'## E001\nREGISTERED\r',b'## E001\n\n## E002\n']
for raw in fixtures:assert A(raw,'x')==B(raw,'x');cases+=1
assert A(b'## E001\nREGISTEREDX\n','x')[0]['status']=='UNCLASSIFIED'
assert len(A(b'## E001\n'*4096,'x'))==4096
for fn in [A,B]:
 for raw in [b'\xff',b'x'*(2**21+1),b'## E001\n'*4097]:
  try:fn(raw,'x')
  except (ValueError,UnicodeDecodeError):cases+=1
  else:raise AssertionError('bad registry accepted')
 names=['reports/E001_draft.md','experiments/E002_plan.md','results/E003/report_artifact_manifest_v2.json','data/metadata/E004_process_partial.json','reports/E0010_other.md']
 regs={'EXPERIMENTS.md':b''.join(('## E00'+str(j)+'\nREGISTERED\n').encode()for j in range(1,6)),'HYPOTHESES.md':b'## E005\nCLOSED\n'}
 a=CA(regs,names);assert a==CB(regs,names)and a['candidate_ids']==['E002','E005'];cases+=1
 for comb in [CA,CB]:
  for bad in [['x','x'],['x'*1025],[1],['x']*20001,None]:
   try:comb(regs,bad)
   except ValueError:cases+=1
   else:raise AssertionError('bad names accepted')
# Agreement must compare full rows, including spans/status; a forged ledger differs.
 changed=copy.deepcopy(a);changed['ledgers']['EXPERIMENTS.md'][0]['heading_span'][0]+=1;assert changed!=a;cases+=1
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*OP009*')if p.is_file()]+[io.REG,'experiments/OP009_REGISTRY_STATUS_INVENTORY_PROTOCOL.md']
io.write('data/metadata/OP009_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,bindings={p:io.sha(p)for p in paths},owned_only=True,actual_registry_parses=0,source_reads=0))
print('OP009 owned parser/name contract qualification PASS; actual snapshots not parsed.')
