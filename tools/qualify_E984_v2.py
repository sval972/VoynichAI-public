from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E984_io as io
from tools.E984_align_A import inspect_problem as A
from tools.E984_align_B import inspect_problem as B
from tools.E984_algorithms_qualification import qualify as algorithms
from tools.E984_summary import qualify as summary
from tools.E984_runtime import qualify as runtime
from tools.E984_qualification_helpers import problem,inputs,fresh
from tools.E984_driver import run
from tools.E918_controller import pack
root=io.BASE+'/qualification/core_v2';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
alg=algorithms();assert alg['status']=='PASS';report=summary();rt=runtime()
def test(name,a='a',b='b',want=True,bad=False,edit=None):
 folder=root+'/case_'+str(len(cases)).zfill(3);spec=problem(folder,a,b)
 if edit:edit(spec)
 values=[]
 for role,fn in [('A',A),('B',B)]:
  try:values.append(fn(copy.deepcopy(spec),folder+'/'+role+'_diagnostics.json'))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,OSError):values.append(None)
 assert values[0]==values[1],name
 if bad:assert values[0]is None,name
 else:assert values[0]is not None and values[0]['prediction_pass']is want,name
 cases.append(dict(name=name,expected='REFUSED'if bad else want));return values[0]
test('unique substitution');test('ambiguous repetition','aa','a',False);test('empty pair','','');test('empty to text','','ab');test('text to empty','ab','');test('CRLF retained','a\r\nb','a\r\nb');test('Unicode multibyte','é🙂','é🙂');test('combining not normalized','é','e\u0301',want=False);test('NUL scalar retained','\0a','\0a')
test('censored fixed bound','a'*4097,'b'*4097,want=None)
test('exact byte scalar cap','é'*32768,'',want=None)
test('byte cap exceeded',b'x'*65537,b'',bad=True);test('scalar cap exceeded','x'*32769,'',bad=True);test('invalid UTF8',b'\xff',b'',bad=True)
for name,edit in [('extra spec',lambda p:p.update(extra=True)),('wrong version',lambda p:p.update(version='wrong')),('wrong direction',lambda p:p.update(orientation='reverse')),('wrong unit',lambda p:p.update(unit='bytes')),('changed costs',lambda p:p.update(costs=dict(match=0,substitution=2,deletion=1,insertion=1))),('bool cost',lambda p:p.update(costs=dict(match=False,substitution=1,deletion=1,insertion=1))),('wrong saturation',lambda p:p.update(optimal_path_count_cap=3)),('bool saturation',lambda p:p.update(optimal_path_count_cap=True)),('widened band',lambda p:p.update(DP_upper_bound_cap=4097)),('bool band',lambda p:p.update(DP_upper_bound_cap=True)),('human source display',lambda p:p.update(source_text_human_display=True)),('request flag',lambda p:p.update(no_new_request_or_native_input=False)),('one input',lambda p:p.update(inputs=p['inputs'][:1])),('bool bytes',lambda p:p['inputs'][0].update(bytes=True)),('size mismatch',lambda p:p['inputs'][0].update(bytes=2)),('SHA mismatch',lambda p:p['inputs'][0].update(sha256='0'*64)),('Git mismatch',lambda p:p['inputs'][0].update(git_blob_sha1='0'*40)),('row extra',lambda p:p['inputs'][0].update(extra=1))]:test(name,bad=True,edit=edit)
flows=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('censored',None)]:
 folder=root+'/full_'+kind;c,src,out,dest=inputs(folder,kind);fresh(c,folder+'/entry');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];assert '**Findings.**'in __import__('tools.E984_summary',fromlist=['report']).report(a);flows.append(kind)
partial=[]
for role in ['producer','reference']:
 for kind,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  folder=root+'/partial_'+role+'_'+kind;c,src,out,dest=inputs(folder)
  def owner(command,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else io.owned(command,stem,timeout)
  a=run(src,out,dest,True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partial.append(role+'_'+kind)
strict=[]
for raw in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}',b'\xff']:
 try:io.decode(raw)
 except(ValueError,UnicodeError):strict.append(True)
 else:raise AssertionError('strict JSON')
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E984_worker.py','producer',root+'/full_positive/source.json',root+'/standalone.json'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']and io.read(root+'/standalone.json')['projection']['prediction_pass']is True
io.write(io.BASE+'/qualification_v2.json',dict(status='PASS',algorithm_qualification=alg,summary_qualification=report,runtime_qualification=rt,frame_cases=cases,fresh_full_outer_flows=flows,real_both_position_partial_controls=partial,strict_JSON_refusals=strict,duplicate_final_refused=duplicate,standalone_success=True,owned_only=True,no_actual_source_UTF8_alignment=True,all_owned_children_ended=True))
print('E984 exhaustive exact-distance/count and owned frame/report/process qualifications PASS; actual historical pair unanalysed.')
