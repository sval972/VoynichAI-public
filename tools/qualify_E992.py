from pathlib import Path
import sys,copy,json,itertools,gzip,hashlib,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E992_io as io
from tools.E992_calibration_A import distance as DA,analyse as CA
from tools.E992_calibration_B import distance as DB,analyse as CB
from tools.E992_control_A import inspect_problem as A
from tools.E992_control_B import inspect_problem as B
from tools.E992_qualification_helpers import problem,inputs,fresh,record,encode,rewrite
from tools.E992_owned_oracle import oracle,constrained
from tools.E992_report import qualify as report
from tools.E992_vertex_qualification import qualify as vertices
from tools.E992_runtime import qualify as runtime
from tools.E992_view import project
from tools.E992_driver import run
from tools.E992_ledger_io import Writer,equal_complete
from tools.E992_input_A import Reader as RA
from tools.E992_input_B import Reader as RB
from src.corpus.abbreviation_pairs import public_row
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False)
strings=[''.join(p)for n in range(5)for p in itertools.product('ab',repeat=n)];math_count=0
for a in strings:
 for b in strings:
  d,u,count=oracle(a,b);assert DA(a,b)==DB(a,b)==d
  for f in [CA,CB]:
   v=f(a,b,['',''],[[a,b]])if a and b else f(a,b,[a],[])if a==b else None
   if v is not None:assert v['global_cost']==d and v['universal_pairs']==u and v['universal_path_count_cap2']==count
  math_count+=1
annotation_count=0;constrained_count=0
def annotation(chunks,spans,enumerate_all=False):
 global annotation_count,constrained_count
 def build(k):return ''.join(chunks[i]+p[k]for i,p in enumerate(spans))+chunks[-1]
 a,b=build(0),build(1);x=CA(a,b,chunks,spans);y=CB(a,b,chunks,spans);assert x==y
 d,u,count=oracle(a,b);expected=sum(oracle(*p)[0]for p in spans)
 assert x['global_cost']==d and x['span_cost']==expected and x['universal_pairs']==u and x['universal_path_count_cap2']==count
 if enumerate_all:assert constrained(a,b,chunks,spans)==expected;constrained_count+=1
 assert d<=expected
 if d==expected:assert x['universal_outside_contradict']==0
 annotation_count+=1;return x
for left,right,x,y in itertools.product(['','a','b'],['','a','b'],['a','b','aa','ab','ba','bb'],['a','b','aa','ab','ba','bb']):annotation([left,right],[[x,y]],len(left+right+x+y)<=5)
for chunks in itertools.product(['','a'],repeat=3):
 for a,b,c,d in itertools.product('ab',repeat=4):annotation(list(chunks),[[a,b],[c,d]],True)
for chunks,spans in [(['é e\u0301','\0\r\n'],[['\ue000','x']]),(['abc'],[]),(['',''],[['a','a']]),(['','b','',''],[['a','ab'],['bc','c'],['x','y']])]:
 v=annotation(chunks,spans,False)
 if len(spans)==3:assert v['cost_gap']==2 and v['contradictions']==[[1,1,2]]
for f in [CA,CB]:
 assert f('ab','ac',['',''],[['ab','ac']],0)['global_cost']is None
 assert f('a','b',['',''],[['a','b']],100,0)['universal_status']=='CENSORED_UNIVERSAL_D_CAP'
 for args in [('a','b',['a'],[]),('a','b',['',''],[['a','']]),('a','b',[1,''],[['a','b']]),('a','b',[''],[['a','b']])]:
  try:f(*args)
  except(ValueError,TypeError):pass
  else:raise AssertionError('annotation refusal')
cases=[]
def test(name,kind='positive',rows=None,edit=None,bad=False,want=True):
 folder=root+'/case_'+str(len(cases)).zfill(3);s=problem(folder,kind,rows)
 if edit:edit(s)
 values=[]
 for label,fn in [('A',A),('B',B)]:
  try:values.append(fn(copy.deepcopy(s),folder+'/'+label+'_diagnostics.json'))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError,zlib.error):values.append(None)
 assert values[0]==values[1],name
 if bad:assert values[0]is None,name
 else:
  assert values[0]is not None and values[0]['prediction_pass']is want,name
  assert len(project(dict(P0='PASS_SCOPED_PROVENANCE',P1=values[0]['P1'],prediction_pass=want,projection=values[0])))<=4096
 cases.append(dict(name=name,expected='REFUSED'if bad else want));return s,values[0],folder
s,v,folder=test('compatible');test('incompatible','negative',want=False);test('censored','censored',want=None);test('counterexample plus censor','mixed',want=False);test('no changed support','nonpass',want=None);test('all original classes/exclusion','all_classes')
for label,fn in [('A',A),('B',B)]:
 path=folder+'/'+label+'_diagnostics.json';prior=io.sha(path)
 try:fn(s,path)
 except FileExistsError:pass
 else:raise AssertionError('no overwrite')
 assert io.sha(path)==prior
for name,edit in [('extra spec',lambda s:s.update(extra=1)),('bad version',lambda s:s.update(version='other')),('bool count',lambda s:s.update(expected_records=True)),('wrong expected total',lambda s:s.update(expected_records=2,expected_excluded=1)),('wrong span count',lambda s:s.update(expected_spans=2)),('wrong class count',lambda s:s.update(expected_classes=dict(unchanged=1,marked_changed=0,marked_unchanged=0))),('changed cap',lambda s:s.update(DP_cell_cap=999999)),('display flag',lambda s:s.update(no_source_text_or_coordinate_human_view_or_request=False)),('wrong SHA',lambda s:s['sources'][0].update(sha256='0'*64)),('wrong bytes',lambda s:s['sources'][0].update(bytes=1)),('bool bytes',lambda s:s['sources'][0].update(bytes=True)),('over compressed cap',lambda s:s['sources'][0].update(bytes=16*2**20+1)),('duplicate sources',lambda s:s['sources'].__setitem__(1,copy.deepcopy(s['sources'][0])))]:test(name,edit=edit,bad=True)
def changed_record(s,fn,public_change=False):
 rows=[record()];fn(rows)
 if public_change:rewrite(s,1,gzip.compress(encode(rows),mtime=0))
 else:rewrite(s,0,gzip.compress(encode(rows),mtime=0))
for name,fn in [('missing ID',lambda rs:rs[0].pop('record_id')),('bool byte',lambda rs:rs[0].update(byte_start=True)),('bad source interval',lambda rs:rs[0].update(byte_end=1001)),('bad status',lambda rs:rs[0].update(status='other')),('bad reason',lambda rs:rs[0].update(reason='not null')),('source flags',lambda rs:rs[0].update(source_flags=['uncertain'])),('changed class',lambda rs:rs[0].update(**{'class':'unchanged'})),('wrong reading',lambda rs:rs[0].update(facs='other')),('wrong chunk',lambda rs:rs[0].update(outside_chunks=['z','q'])),('wrong marker role',lambda rs:rs[0]['spans'][0].update(extra={})),('empty marker',lambda rs:rs[0]['spans'][0]['facs'].update(text='')),('bad marker bounds',lambda rs:rs[0]['spans'][0]['dipl'].update(byte_start=True)),('missing marker path',lambda rs:rs[0]['spans'][0]['facs'].pop('source_path')),('duplicate ID',lambda rs:rs.append(copy.deepcopy(rs[0]))),('excluded raw payload',lambda rs:rs[0].update(status='excluded',reason='owned'))]:test(name,edit=lambda s,fn=fn:changed_record(s,fn),bad=True)
for name,fn in [('public mismatch',lambda rs:rs[0].update(physical_label='other')),('stream count mismatch',lambda rs:rs.clear())]:test(name,edit=lambda s,fn=fn:changed_record(s,fn,True),bad=True)
raw_cases=[('duplicate JSON',b'{"x":1,"x":2}\n'),('nonfinite',b'{"x":NaN}\n'),('surrogate',b'{"x":"\\ud800"}\n'),('UTF8',b'\xff\n'),('missing LF',b'{}'),('blank line',b'\n')]
for name,raw in raw_cases:test(name,edit=lambda s,raw=raw:rewrite(s,0,gzip.compress(raw,mtime=0)),bad=True)
for name,fn in [('truncated gzip',lambda b:b[:-3]),('bad CRC',lambda b:b[:-8]+bytes([b[-8]^1])+b[-7:]),('nonzero trailer',lambda b:b+b'X'),('empty member source',lambda b:b'')]:test(name,edit=lambda s,fn=fn:rewrite(s,0,fn(io.local(s['sources'][0]['path']).read_bytes())),bad=True)
def concat(s):
 for index in [0,1]:
  raw=gzip.decompress(io.local(s['sources'][index]['path']).read_bytes()).replace(b'\n',b'\r\n');middle=len(raw)//2;rewrite(s,index,gzip.compress(raw[:middle],mtime=0)+gzip.compress(raw[middle:],mtime=0)+b'\0'*7)
test('concatenated members CRLF terminal zero padding',edit=concat)
reader_checks=0
for cls in [RA,RB]:
 source=s['sources'][0]
 for streamcap,linecap,recordcap in [(1,2**20,100),(2**20,1,100),(2**20,2**20,0)]:
  try:list(cls(source,streamcap,linecap,recordcap))
  except(ValueError,OSError,EOFError,zlib.error):reader_checks+=1
  else:raise AssertionError('input cap')
ledger_root=root+'/ledger';io.local(ledger_root).mkdir();paths=[];receipts=[]
for name in ['a','b']:
 p=io.local(ledger_root+'/'+name+'.gz');w=Writer(p,1000);w.add(dict(owned=1));receipts.append(w.receipt());paths.append(p)
assert equal_complete(*paths,*receipts,1000)
assert not equal_complete(paths[0],io.local(ledger_root+'/missing.gz'),*receipts,1000)
assert not equal_complete(*paths,*receipts,1)
badreceipt=copy.deepcopy(receipts[0]);badreceipt['rows']+=1;assert not equal_complete(*paths,badreceipt,badreceipt,1000)
paths[1].write_bytes(paths[1].read_bytes()[:-1]);assert not equal_complete(*paths,*receipts,1000)
for name,cap,row in [('small',1,dict(owned=1)),('line',2**21,dict(owned='x'*2**20))]:
 w=Writer(io.local(ledger_root+'/'+name+'.gz'),cap)
 try:w.add(row)
 except ValueError:pass
 else:raise AssertionError('ledger cap')
 finally:w.close()
flows=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('nonpass',None),('censored',None),('mixed',False)]:
 folder=root+'/full_'+kind;c,src,out,dest=inputs(folder,kind);fresh(c,folder+'/entry');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];assert a['complete_numeric_ledger_bytes_identical']is(None if kind=='refusal'else True);flows.append(kind)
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
   elif kind=='ledger':p=io.local(stem+'_ledger.jsonl.gz');p.write_bytes(p.read_bytes()+b'X')
   else:io.local(stem+'_ledger_complete.json').rename(io.local(stem+'_withheld_owned_receipt.json'))
  return t
 a=run(src,out,dest,True,change);assert a['P0']=='NOT_READY_ACTOR_DISAGREEMENT'and a['prediction_pass']is None;disagreements.append(kind)
io.write(io.BASE+'/qualification.json',dict(status='PASS',vertex_qualification=vertices(),exhaustive_binary_distance_pairs=math_count,annotation_cases=annotation_count,explicit_all_path_constrained_oracles=constrained_count,cases=cases,reader_cap_refusals=reader_checks,exact_negative_universal_outside_triple=True,logical_ledger_bounds_full_bytes_missing_mutation_receipts=True,diagnostic_no_overwrite=True,fresh_full_outer_flows=flows,real_both_position_partial_controls=partials,real_disagreement_controls=disagreements,report_qualification=report(),runtime_qualification=runtime(),all_owned_children_ended=True,no_actual_cache_decoding=True))
print('E992 owned mathematical/editorial/frame/gzip/ledger/process/report qualification PASS; no actual paired cache decoded.')
