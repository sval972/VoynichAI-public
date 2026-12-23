from pathlib import Path
import sys,copy,json,gzip,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E995_io as io
from tools.E995_control_A import inspect_problem as A
from tools.E995_control_B import inspect_problem as B
from tools.E995_qualification_helpers import problem,inputs,fresh,rewrite,owned_values
from tools.E995_report import qualify as report
from tools.E995_runtime import qualify as runtime
from tools.E995_view import project
from tools.E995_driver import run
from tools.E995_input_A import read_all as read_A
from tools.E995_input_B import read_all as read_B
from tools.E991_ledger_io import Writer,equal_complete
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def test(name,kind='positive',edit=None,bad=False,want=True,stop=None):
 folder=root+'/case_'+str(len(cases)).zfill(3);s=problem(folder,kind)
 if edit:edit(s)
 values=[]
 for label,fn in [('A',A),('B',B)]:
  try:values.append(fn(copy.deepcopy(s),folder+'/'+label+'_diagnostics.json',**({'stop_after':stop}if stop is not None else{})))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError,zlib.error,AssertionError):values.append(None)
 assert values[0]==values[1],name
 if bad:assert values[0]is None,name
 else:
  assert values[0]is not None and values[0]['prediction_pass']is want,name
  assert len(project(dict(P0='PASS_SCOPED_PROVENANCE',P1=values[0]['P1'],prediction_pass=want,projection=values[0])))<=4096
 cases.append(dict(name=name,expected='REFUSED_OR_ASSERTED'if bad else want));return s,values[0],folder
s,value,folder=test('edge obstruction positive');test('new anchored support negative','negative',want=False);test('new unanchored power and old positive baseline','baseline',want=False);test('mixed old and new support','mixed',want=False);test('owned complete input stop0','negative',want=None,stop=0);test('owned complete input partial stop','negative',want=None,stop=1)
for label,fn in [('A',A),('B',B)]:
 path=folder+'/'+label+'_diagnostics.json';h=io.sha(path)
 try:fn(s,path)
 except FileExistsError:pass
 else:raise AssertionError('no overwrite')
 assert io.sha(path)==h
for name,edit in [('extra spec',lambda s:s.update(extra=1)),('wrong version',lambda s:s.update(version='wrong')),('changed cap',lambda s:s.update(input_byte_cap=1)),('bool bounds',lambda s:s.update(bounds=[True,2,4])),('source-free mislabel',lambda s:s.update(fresh_reused_native_TRAIN_body_and_shape_analysis=False)),('protected input permission',lambda s:s.update(no_validation_final_or_image_input=False)),('wrong expected questions',lambda s:s['expected'].update(questions=1)),('bool expected cells',lambda s:s['expected'].update(cells=True)),('wrong resource views',lambda s:s['expected'].update(vocabularies=['OTHER'])),('bad source SHA',lambda s:s['inputs']['questions'].update(sha256='0'*64)),('bool source size',lambda s:s['inputs']['resources'].update(bytes=True)),('missing input',lambda s:s['inputs'].pop('targets')),('duplicate source path',lambda s:s['inputs'].__setitem__('cells',copy.deepcopy(s['inputs']['targets'])))]:test(name,edit=edit,bad=True)
def change(s,key,fn):
 value=owned_values(s)[key];fn(value);rewrite(s,key,value)
for name,key,fn in [('validation role refused','split_metadata',lambda x:x['owned_folio_0'].update(split='validation')),('final role refused','split_metadata',lambda x:x['owned_folio_0'].update(split='test')),('missing folio role','split_metadata',lambda x:x.pop('owned_folio_0')),('missing target reference','targets',lambda x:x[0].update(references=[])),('bad target group','targets',lambda x:x[0].update(cohort='OTHER')),('duplicate target','targets',lambda x:x.__setitem__(1,copy.deepcopy(x[0]))),('bad target exponent','targets',lambda x:x[0]['power'].update(maximal_exponent=True)),('oversized target power before allocation','targets',lambda x:x[0]['power'].update(maximal_exponent=32768)),('resource bad power','resources',lambda x:x[0]['power'].update(maximal_exponent=2)),('resource empty','resources',lambda x:x[0].update(word='')),('question target mismatch','questions',lambda x:x[0]['target'].update(word='other')),('question bool parameter','questions',lambda x:x[0]['parameters'].update(root_length=True)),('question unexpected parameter','questions',lambda x:x[0]['parameters'].update(extra=1)),('question duplicate ownership','cells',lambda x:x[0]['question_ids'].append(0)),('missing cell question','cells',lambda x:x[0].update(question_ids=[])),('bad bound','cells',lambda x:x[0].update(L=3)),('duplicate cell','cells',lambda x:x.__setitem__(1,copy.deepcopy(x[0]))),('old cache bad representative','old_neighbor_cache',lambda x:x[0].update(representative_question=100000)),('old cache duplicate signature','old_neighbor_cache',lambda x:x.__setitem__(1,copy.deepcopy(x[0]))),('old neighbor ID type','old_neighbor_cache',lambda x:x[0].update(neighbor_source_row_ids=[True])),('old question missing cache','old_question_outcomes',lambda x:x[0].update(cache_id=100)),('old question bool count','old_question_outcomes',lambda x:x[0].update(neighbor_count=False))]:test(name,edit=lambda s,key=key,fn=fn:change(s,key,fn),bad=True)
def three_type_domain(s):
 data=owned_values(s);t=data['targets'][0];t['power']=dict(length=9,maximal_exponent=3,primitive_root_length=3,primitive_root=['a','b','c']);t['word']='abcabcabc';rewrite(s,'targets',data['targets'])
test('whole-cache theorem domain refusal',edit=three_type_domain,bad=True)
for key in ['questions','resources','old_neighbor_cache','cells']:
 for name,raw in [('duplicate JSON',b'{"x":1,"x":2}\n'),('nonfinite',b'{"x":NaN}\n'),('surrogate',b'{"x":"\\ud800"}\n'),('UTF8',b'\xff\n')]:
  body=gzip.compress(raw,mtime=0)if key in ['questions','resources']else raw;test(name+' '+key,edit=lambda s,key=key,body=body:rewrite(s,key,body,True),bad=True)
for name,fn in [('truncated gzip',lambda b:b[:-3]),('bad CRC',lambda b:b[:-8]+bytes([b[-8]^1])+b[-7:]),('nonzero trailer',lambda b:b+b'X')]:test(name,edit=lambda s,fn=fn:rewrite(s,'questions',fn(io.local(s['inputs']['questions']['path']).read_bytes()),True),bad=True)
def concat(s):
 for key in ['questions','resources']:
  raw=gzip.decompress(io.local(s['inputs'][key]['path']).read_bytes()).replace(b'\n',b'\r\n');middle=len(raw)//2;rewrite(s,key,gzip.compress(raw[:middle],mtime=0)+gzip.compress(raw[middle:],mtime=0)+b'\0'*7,True)
test('concatenated gzip CRLF terminal zeros',edit=concat)
reader_caps=0
for reader in [read_A,read_B]:
 for name,value in [('decoded_gzip_cap',1),('JSONL_line_cap',1),('record_cap',0)]:
  bounded=copy.deepcopy(s);bounded[name]=value
  try:reader(bounded)
  except(ValueError,OSError,EOFError,zlib.error):reader_caps+=1
  else:raise AssertionError('owned reader cap')
ledger=root+'/ledger';io.local(ledger).mkdir();paths=[];receipts=[]
for label in ['a','b']:
 path=io.local(ledger+'/'+label+'.gz');writer=Writer(path,1000);writer.add(dict(owned=1));paths.append(path);receipts.append(writer.receipt())
assert equal_complete(*paths,*receipts,1000)and not equal_complete(paths[0],io.local(ledger+'/MISSING.gz'),*receipts,1000)and not equal_complete(*paths,*receipts,1);paths[1].write_bytes(paths[1].read_bytes()+b'X');assert not equal_complete(*paths,*receipts,1000)
flows=[]
for kind,want in [('positive',True),('negative',False),('baseline',False),('mixed',False),('refusal',None),('nonpass',None)]:
 folder=root+'/full_'+kind;c,src,out,dest=inputs(folder,kind);fresh(c,folder+'/entry');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];assert a['complete_numeric_ledger_bytes_identical']is(None if kind in ['refusal','nonpass']else True);flows.append(kind)
folder=root+'/owned_driver_censor';c,src,out,dest=inputs(folder,'negative')
def censor_owner(command,stem,timeout):return io.owned(command+['--owned-stop'],stem,timeout)
a=run(src,out,dest,True,censor_owner);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None and a['projection']['completed_queries']==0 and a['complete_numeric_ledger_bytes_identical']is True
partials=[]
for role in ['producer','reference']:
 for kind,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  folder=root+'/partial_'+role+'_'+kind;c,src,out,dest=inputs(folder)
  def owner(command,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else io.owned(command,stem,timeout)
  a=run(src,out,dest,True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partials.append(role+'_'+kind)
disagreements=[]
for kind in ['projection','ledger','missing_receipt']:
 folder=root+'/disagreement_'+kind;c,src,out,dest=inputs(folder)
 def changed(command,stem,timeout):
  t=io.owned(command,stem,timeout)
  if command[7]=='producer':
   if kind=='projection':r=io.read(command[-1]);r['projection']['P1']='OWNED_DIFFERENT';io.local(command[-1]).write_text(json.dumps(r),encoding='utf8')
   elif kind=='ledger':p=io.local(stem+'_ledger.jsonl.gz');p.write_bytes(p.read_bytes()+b'X')
   else:io.local(stem+'_ledger_complete.json').rename(io.local(stem+'_withheld_owned_receipt.json'))
  return t
 a=run(src,out,dest,True,changed);assert a['P0']=='NOT_READY_ACTOR_DISAGREEMENT'and a['prediction_pass']is None;disagreements.append(kind)
try:project(dict(P0='PASS_SCOPED_PROVENANCE',P1='x'*5000,prediction_pass=None,projection=None))
except ValueError:pass
else:raise AssertionError('view overcap')
math=io.read(io.BASE+'/math_qualification.json');assert math['status']=='PASS'and math['teacher_questions']==94080
for p,h in math['algorithm_bindings'].items():assert io.sha(p)==h,p
io.write(io.BASE+'/qualification.json',dict(status='PASS',cases=cases,reader_cap_refusals=reader_caps,math_qualification_SHA256=io.sha(io.BASE+'/math_qualification.json'),recorded_validation_final_unknown_TRAIN_roles_and_domain_refused_before_matching=True,full_input_grid_reference_power_and_old_cache_correspondence=True,full_ledger_missing_mutation_bytes_and_checkpoint_no_overwrite=True,owned_driver_complete_censored_metadata=True,fresh_full_outer_flows=flows,real_both_position_partial_controls=partials,real_disagreement_controls=disagreements,overcap_projection_refused=True,report_qualification=report(),runtime_qualification=runtime(),all_owned_children_ended=True,no_actual_native_or_resource_cache_body_decoded=True))
print('E995 owned complete-frame/TRAIN-role/domain/shape/ledger/censor/process/report checks PASS; actual native/resource caches closed.')
