from pathlib import Path
import sys,copy,json,gzip,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E993_io as io
from tools.E993_control_A import inspect_problem as A
from tools.E993_control_B import inspect_problem as B
from tools.E993_qualification_helpers import problem,inputs,fresh,record,encode,rewrite
from tools.E993_math_qualification import qualify as math
from tools.E993_report import qualify as report
from tools.E993_runtime import qualify as runtime
from tools.E993_view import project
from tools.E993_driver import run
from tools.E991_input_A import Reader as RA
from tools.E991_input_B import Reader as RB
from tools.E991_ledger_io import Writer,equal_complete
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def test(name,kind='positive',rows=None,edit=None,bad=False,want=True):
 folder=root+'/case_'+str(len(cases)).zfill(3);s=problem(folder,kind,rows)
 if edit:edit(s)
 values=[]
 for label,fn in [('A',A),('B',B)]:
  try:values.append(fn(copy.deepcopy(s),folder+'/'+label+'_diagnostics.json'))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError,zlib.error,AssertionError):values.append(None)
 assert values[0]==values[1],name
 if bad:assert values[0]is None,name
 else:
  assert values[0]is not None and values[0]['prediction_pass']is want,name
  assert len(project(dict(P0='PASS_SCOPED_PROVENANCE',P1=values[0]['P1'],prediction_pass=want,projection=values[0])))<=4096
 cases.append(dict(name=name,expected='REFUSED_OR_ASSERTED'if bad else want));return s,values[0],folder
s,v,folder=test('length certificate');test('count-only certificate','histogram');test('order gap','order',want=False);test('incompatible annotation','negative',want=False);test('original cost censor','censored',want=None);test('counterexample plus censor half boundary','mixed',want=False);test('no changed support','nonpass',want=None);test('all original classes and exclusion','all_classes')
for label,fn in [('A',A),('B',B)]:
 path=folder+'/'+label+'_diagnostics.json';before=io.sha(path)
 try:fn(s,path)
 except FileExistsError:pass
 else:raise AssertionError('no overwrite')
 assert io.sha(path)==before
for name,edit in [('extra spec',lambda s:s.update(extra=1)),('bad version',lambda s:s.update(version='other')),('changed ledger cap',lambda s:s.update(ledger_cap=1)),('display flag',lambda s:s.update(no_source_text_or_character_count_table_output=False)),('changed base cap',lambda s:s['base_source_spec'].update(DP_cell_cap=1)),('bool count',lambda s:s['base_source_spec'].update(expected_records=True)),('wrong total',lambda s:s['base_source_spec'].update(expected_records=2,expected_excluded=1)),('wrong spans',lambda s:s['base_source_spec'].update(expected_spans=2)),('wrong raw SHA',lambda s:s['base_source_spec']['sources'][0].update(sha256='0'*64)),('bad compressed size',lambda s:s['base_source_spec']['sources'][0].update(bytes=True)),('wrong reference SHA',lambda s:s['reference_ledgers']['producer'].update(sha256='0'*64)),('wrong reference decoded hash',lambda s:[r.update(decoded_sha256='0'*64)for r in s['reference_ledgers'].values()]),('wrong reference decoded size',lambda s:[r.update(decoded_bytes=1)for r in s['reference_ledgers'].values()]),('wrong reference rowcount',lambda s:[r.update(records=2)for r in s['reference_ledgers'].values()]),('bool reference rows',lambda s:[r.update(records=True)for r in s['reference_ledgers'].values()]),('over reference cap',lambda s:[r.update(bytes=16*2**20+1)for r in s['reference_ledgers'].values()]),('missing reference role',lambda s:s['reference_ledgers'].pop('reference'))]:test(name,edit=edit,bad=True)
def numeric_edit(s,fn):
 rows=[json.loads(line)for line in gzip.decompress(io.local(s['reference_ledgers']['producer']['path']).read_bytes()).splitlines()];fn(rows);rewrite(s,2,gzip.compress(encode(rows),mtime=0))
for name,fn in [('numeric ordinal',lambda rs:rs[0].update(ordinal=1)),('bool numeric ordinal',lambda rs:rs[0].update(ordinal=True)),('numeric ID',lambda rs:rs[0].update(record_id_SHA256='0'*64)),('numeric source bytes',lambda rs:rs[0].update(source_byte_end=899)),('numeric class',lambda rs:rs[0].update(original_class='unchanged')),('numeric raw hash',lambda rs:rs[0]['reading_hashes'].update(facs='0'*64)),('numeric flags',lambda rs:rs[0].update(source_flags_SHA256='0'*64)),('numeric extra field',lambda rs:rs[0].update(extra=1)),('missing numeric field',lambda rs:rs[0].pop('calibration')),('bool old cost',lambda rs:rs[0]['calibration'].update(global_cost=True)),('wrong old gap',lambda rs:rs[0]['calibration'].update(cost_gap=1)),('duplicate numeric row',lambda rs:rs.append(copy.deepcopy(rs[0]))),('missing numeric row',lambda rs:rs.clear())]:test(name,edit=lambda s,fn=fn:numeric_edit(s,fn),bad=True)
def private_edit(s,fn):
 rows=[record()];fn(rows);rewrite(s,0,gzip.compress(encode(rows),mtime=0))
for name,fn in [('missing raw ID',lambda rs:rs[0].pop('record_id')),('bad raw status',lambda rs:rs[0].update(status='other')),('wrong private reading',lambda rs:rs[0].update(facs='other')),('wrong chunk frame',lambda rs:rs[0].update(outside_chunks=['z','q'])),('bad span provenance',lambda rs:rs[0]['spans'][0]['facs'].update(byte_start=True)),('duplicate private ID',lambda rs:rs.append(copy.deepcopy(rs[0])))]:test(name,edit=lambda s,fn=fn:private_edit(s,fn),bad=True)
for index in [0,1,2]:
 for name,raw in [('duplicate JSON',b'{"x":1,"x":2}\n'),('nonfinite',b'{"x":NaN}\n'),('surrogate',b'{"x":"\\ud800"}\n'),('UTF8',b'\xff\n'),('missing LF',b'{}')]:test(name+' stream'+str(index),edit=lambda s,raw=raw,index=index:rewrite(s,index,gzip.compress(raw,mtime=0)),bad=True)
for name,fn in [('truncated gzip',lambda b:b[:-3]),('bad CRC',lambda b:b[:-8]+bytes([b[-8]^1])+b[-7:]),('nonzero trailer',lambda b:b+b'X')]:test(name,edit=lambda s,fn=fn:rewrite(s,0,fn(io.local(s['base_source_spec']['sources'][0]['path']).read_bytes())),bad=True)
def concat(s):
 for index in [0,1,2]:
  descriptor=s['base_source_spec']['sources'][index]if index<2 else s['reference_ledgers']['producer'];body=gzip.decompress(io.local(descriptor['path']).read_bytes()).replace(b'\n',b'\r\n');middle=len(body)//2;rewrite(s,index,gzip.compress(body[:middle],mtime=0)+gzip.compress(body[middle:],mtime=0)+b'\0'*7)
test('concatenated members CRLF zero padding',edit=concat)
reader_caps=0
for cls in [RA,RB]:
 for streamcap,linecap,recordcap in [(1,2**20,100),(2**20,1,100),(2**20,2**20,0)]:
  try:list(cls(s['base_source_spec']['sources'][0],streamcap,linecap,recordcap))
  except(ValueError,OSError,EOFError,zlib.error):reader_caps+=1
  else:raise AssertionError('input cap')
ledger=root+'/ledger';io.local(ledger).mkdir();paths=[];receipts=[]
for name in ['a','b']:
 path=io.local(ledger+'/'+name+'.gz');writer=Writer(path,1000);writer.add(dict(owned=1));receipts.append(writer.receipt());paths.append(path)
assert equal_complete(*paths,*receipts,1000)and not equal_complete(paths[0],io.local(ledger+'/MISSING.gz'),*receipts,1000)and not equal_complete(*paths,*receipts,1)
wrong=copy.deepcopy(receipts[0]);wrong['rows']+=1;assert not equal_complete(*paths,wrong,wrong,1000);paths[1].write_bytes(paths[1].read_bytes()[:-1]);assert not equal_complete(*paths,*receipts,1000)
flows=[]
for kind,want in [('positive',True),('histogram',True),('order',False),('negative',False),('refusal',None),('nonpass',None),('censored',None),('mixed',False)]:
 folder=root+'/full_'+kind;c,src,out,dest=inputs(folder,kind);fresh(c,folder+'/entry');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended']and a['complete_numeric_ledger_bytes_identical']is(None if kind=='refusal'else True);flows.append(kind)
partials=[]
for role in ['producer','reference']:
 for kind,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  folder=root+'/partial_'+role+'_'+kind;c,src,out,dest=inputs(folder)
  def owner(command,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else io.owned(command,stem,timeout)
  a=run(src,out,dest,True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partials.append(role+'_'+kind)
disagreements=[]
for kind in ['projection','ledger','missing_receipt']:
 folder=root+'/disagreement_'+kind;c,src,out,dest=inputs(folder)
 def change(command,stem,timeout):
  t=io.owned(command,stem,timeout)
  if command[7]=='producer':
   if kind=='projection':v=io.read(command[-1]);v['projection']['P1']='OWNED_DIFFERENT';io.local(command[-1]).write_text(json.dumps(v),encoding='utf8')
   elif kind=='ledger':path=io.local(stem+'_ledger.jsonl.gz');path.write_bytes(path.read_bytes()+b'X')
   else:io.local(stem+'_ledger_complete.json').rename(io.local(stem+'_withheld_owned_receipt.json'))
  return t
 a=run(src,out,dest,True,change);assert a['P0']=='NOT_READY_ACTOR_DISAGREEMENT'and a['prediction_pass']is None;disagreements.append(kind)
too_long={'P0':'PASS_SCOPED_PROVENANCE','P1':'x'*5000,'prediction_pass':None,'projection':None}
try:project(too_long)
except ValueError:pass
else:raise AssertionError('no shortened view')
io.write(io.BASE+'/qualification.json',dict(status='PASS',math_qualification=math(),cases=cases,reader_cap_refusals=reader_caps,full_reference_row_frame_and_source_reconstruction_checked=True,logical_ledger_full_bytes_missing_mutation_receipts=True,diagnostic_no_overwrite=True,overcap_projection_refused=True,fresh_full_outer_flows=flows,real_both_position_partial_controls=partials,real_disagreement_controls=disagreements,report_qualification=report(),runtime_qualification=runtime(),all_owned_children_ended=True,no_actual_cache_or_distance_computation=True))
print('E993 owned sharp bounds/source-reference/frame/ledger/process/report checks PASS; no actual cache or edit DP run.')
