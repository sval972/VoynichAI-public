from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E971_io as io
from tools.E971_counter_A import inspect_problem as A
from tools.E971_counter_B import inspect_problem as B
from tools.E971_qualification_helpers import problem,inputs,fresh
from tools.E971_driver import run
from tools.E918_controller import pack
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def test(name,value,want=None,bad=False):
 out=[]
 for f in [A,B]:
  try:out.append(f(copy.deepcopy(value)))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):out.append(None)
 assert out[0]==out[1],name
 if bad:assert out[0]is None,name
 else:assert out[0]is not None and out[0]['prediction_pass']is want,name
 cases.append(dict(name=name,expected='REFUSED'if bad else want));return out[0]
for N,M,r in [(2,2,2),(1,1,1),(1,3,2),(2,1,1),(3,2,1),(2,3,4),(4,4,4),(2,2,1)]:
 p=test('dimensions_'+str((N,M,r)),problem(N,M,r),N>=2);E=N*M*r;cs=p['conditions'];assert p['event_count']==E and p['entity_count']==N*M
 assert cs['known_context']['correct_events']==cs['disjoint_erased']['correct_events']==E and cs['known_context']['address_collision_pairs']==cs['disjoint_erased']['address_collision_pairs']==0
 assert cs['erased_context']['candidate_counts']==[N]*E and cs['erased_context']['address_collision_pairs']==M*N*(N-1)//2 and cs['wrong_context']['wrong_unique_events']==(E if N>1 else 0)
 if N>1:assert cs['erased_context']['unique_events']==0 and all(v['shared_Jaccard']==[M,M]and v['disjoint_Jaccard']==[0,2*M]for v in p['vocabulary_overlap'])
p=problem();p['assignments'].reverse();assert test('row order',p,True)==A(problem());p=problem()
for row in p['assignments']:row['entity_id']=100-row['entity_id']
v=test('noncanonical IDs',p,True);assert v['event_entity_ids']==[100,100,99,99,98,98,97,97]
for name,edit in [('missing root',lambda p:p.pop('keys')),('extra root',lambda p:p.update(extra=1)),('wrong version',lambda p:p.update(version='wrong')),('boolean repeats',lambda p:p.update(repetitions=True)),('zero repeats',lambda p:p.update(repetitions=0)),('over repeats',lambda p:p.update(repetitions=5)),('empty namespaces',lambda p:p.update(namespaces=[])),('namespace type',lambda p:p.update(namespaces=False)),('duplicate namespaces',lambda p:p.update(namespaces=['A','A'])),('namespace overflow',lambda p:p.update(namespaces=list('ABCDE'))),('empty keys',lambda p:p.update(keys=[])),('duplicate keys',lambda p:p.update(keys=['k0','k0'])),('nonASCII namespace',lambda p:p['namespaces'].__setitem__(0,'é')),('underscore key',lambda p:p['keys'].__setitem__(0,'k_0')),('invalid first char',lambda p:p['keys'].__setitem__(0,'0k')),('long key',lambda p:p['keys'].__setitem__(0,'k'*17)),('nonlist rows',lambda p:p.update(assignments={})),('missing pair',lambda p:p['assignments'].pop()),('duplicate pair',lambda p:p['assignments'].__setitem__(1,copy.deepcopy(p['assignments'][0]))),('duplicate entity',lambda p:p['assignments'][1].update(entity_id=0)),('boolean entity',lambda p:p['assignments'][0].update(entity_id=True)),('negative entity',lambda p:p['assignments'][0].update(entity_id=-1)),('extra row',lambda p:p['assignments'][0].update(extra=1)),('unknown namespace',lambda p:p['assignments'][0].update(namespace='C')),('unknown key',lambda p:p['assignments'][0].update(key='k2')),('row type',lambda p:p['assignments'].__setitem__(0,False))]:
 v=problem();edit(v);test(name,v,bad=True)
full=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('edge',True)]:
 stem=root+'/full_'+kind;c,source,out,dest=inputs(stem,kind);fresh(c,stem+'/outer');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];full.append(kind)
partial=[]
for role in ['producer','reference']:
 for kind,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  stem=root+'/partial_'+role+'_'+kind;c,source,out,dest=inputs(stem)
  def owner(command,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else io.owned(command,stem,timeout)
  a=run(source,out,dest,True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partial.append(role+'_'+kind)
strict=[]
for b in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}',b'\xff']:
 try:io.decode(b)
 except(ValueError,UnicodeError):strict.append(True)
 else:raise AssertionError('strict JSON')
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E971_worker.py','producer',root+'/full_positive/source.json',root+'/standalone.json'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']and io.read(root+'/standalone.json')['projection']['prediction_pass']is True
io.write(io.BASE+'/qualification.json',dict(status='PASS',cases=cases,fresh_full_outer_flows=full,real_both_position_partial_controls=partial,strict_JSON_refusals=strict,duplicate_final_refused=duplicate,standalone_success=True,owned_only=True,new_source_or_pixel_requests=0,actual_frozen_evaluation_not_run=True,all_owned_children_ended=True));print('E971 owned constructive-count/schema/fullfinal/process qualification PASS; no native/source data.')
