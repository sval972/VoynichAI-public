from pathlib import Path
import sys,json,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1094_io as io
from tools.E1094_selector_A import project as A,PREFIX,SUFFIX
from tools.E1094_selector_B import project as B
from tools.E1094_owned import bind,envelope
from tools.E1094_capture import link
from tools.E1094_driver import run
root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False);checks=0;call=io.read(io.SPEC)['call']
def check(v,bad=False):
 global checks
 e=envelope(v);vals=[]
 for f in [A,B]:
  try:r=f(e,call)
  except Exception:r='REFUSED'
  vals.append(r)
 assert vals[0]==vals[1]and(vals[0]=='REFUSED')==bad;checks+=1;return vals[0]
for v in [None,False,True,0,1,1.25,-7,'',[],{},'NO_RESULTS',{'content':[{'type':'text','text':'OWNED documentation YYMM'}]},dict(z='\x00\x08\x0c\x1f\x7f\"\\/\r\n\t é𐐀',a=[None,True,False,{'f':1.25}])]:check(v)
for c in range(128):check(chr(c))
for n in [128,255,256,2047,2048,65535,65536,1114111]:check(chr(n))
for v in ['\ud800','\udfff',float('nan'),float('inf'),{'isError':1}]:check(v,True)
for v in [{'isError':True,'content':[dict(type='text',text='OWNED SECRET')]},dict(isError=False)]:check(v)
padding=24576-len((PREFIX+'""'+SUFFIX).encode());assert check('x'*padding)['view_bytes']==24576;check('x'*(padding+1),True)
for field,value in [('index',True),('index',1),('tool_raised',1),('started_utc','2026-10-23T00:00:00'),('finished_utc','2020-01-01T00:00:00Z'),('call_args',{})]:
 e=envelope('OWNED');e[field]=value
 for f in [A,B]:
  try:f(e,call)
  except Exception:checks+=1
  else:raise AssertionError('invalid envelope')
e=envelope('OWNED',True);assert A(e,call)==B(e,call)and A(e,call)['view']is None;checks+=1
p=bind(root+'/linked',dict(content=[dict(type='text',text='OWNED prose')]));raw=io.local(p['raw']).read_bytes();orig=io.local(p['original']).read_bytes();assert link(raw,orig,p)is True;checks+=1
end=raw.rfind(b'}');padded=raw[:end]+b' '*(4194304-len(raw))+raw[end:];assert len(padded)==4194304 and link(padded,orig,p)is True and link(padded+b' ',orig,p)is None;checks+=1
for kind in ['different_original','extra_field','bad_date','duplicate_key','bad_utf8','overcap']:
 raw2=raw;orig2=orig
 if kind=='different_original':orig2=b'"OTHER"'
 elif kind=='extra_field':e=io.read(p['raw']);e['extra']=1;raw2=json.dumps(e).encode()
 elif kind=='bad_date':e=io.read(p['raw']);e['started_utc']='BAD';raw2=json.dumps(e).encode()
 elif kind=='duplicate_key':raw2=b'{"index":0,"index":0}'
 elif kind=='bad_utf8':raw2=b'\xff'
 else:raw2=b'x'*4194305
 try:ok=link(raw2,orig2,p)
 except Exception:ok=False
 assert ok is not True;checks+=1
for i,fault in enumerate([None]+[f+':'+r for r in ['A','B']for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']]):
 qroot=root+'/flow_'+str(i);pr=bind(qroot,dict(owned='YYMM and entry date scope'));cfg=dict(problem=pr)
 if fault:f,r=fault.split(':');cfg['faults']={r:f}
 cp=qroot+'/config.json';io.write(cp,cfg);a=run(cp,qroot+'/run',True)
 if fault:assert a['P0']!='PASS_SCOPED_PROVENANCE'
 else:assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['complete_ledgers_identical']and a['projection']['view']
 assert a['all_owned_children_ended'];checks+=1
from tools.E1094_assessment_qualification import run as assessment_controls
def add(value):
 global checks
 assert value;checks+=1
assessment_controls(add)
for role in ['A','B']:
 for fault in ['binding_mutation','wrong_runtime_context','runtime_hash_mutation','runtime_dependency_missing']:
  qroot=root+'/gate_'+role+'_'+fault;pr=bind(qroot,dict(owned='GATE CHECK'));cp=qroot+'/config.json';io.write(cp,dict(problem=pr,faults={role:fault}));a=run(cp,qroot+'/run',True)
  add(a['P0']!='PASS_SCOPED_PROVENANCE' and a['all_owned_children_ended'])
  r=io.read(next(x['result'] for x in a['actors'] if x['role']==role));add(r['runtime_gate_pass'] is False and type(r['reader_callback_entries']) is int and r['reader_callback_entries']==0)
from tools.E1094_lifecycle import exact_return
owned=b'OWNED COMPLETE ASCII\n'
for r,want in [(dict(exit_code=0,output=owned.decode()),True),(dict(exit_code=True,output=owned.decode()),False),(dict(exit_code=1,output=owned.decode()),False),(dict(exit_code=0,output=owned.decode()[:-1]),False),(dict(exit_code=0,output=owned.decode(),session_id=1),False)]:
 try:got=exact_return(r,owned)
 except Exception:got=False
 add(got is want)
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1094*')if p.is_file()and p.suffix=='.py'];paths+=['tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E1010_process_tree_v2.py','data/metadata/E1094_input_spec.json'];io.write('data/metadata/E1094_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_source_calls=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1094 owned whole-value encoding/envelope/caps/process/receipt qualification PASS; no source call.')
