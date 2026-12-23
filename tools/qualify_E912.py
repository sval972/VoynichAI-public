from pathlib import Path
import sys,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E912_io as io
from tools.E912_connector import measure as A
from tools.E912_connector_reference import measure as B
from tools.E912_summary import summarize as SA
from tools.E912_summary_reference import summarize as SB
from tools.E912_audit import audit,same
Q=io.BASE+'/qualification';io.local(Q).mkdir(parents=True,exist_ok=False);cases=[]
def mask(*rows):return [[int(x)for x in row]for row in rows]
fixtures=[('empty',mask('0000','0000','0000','0000'),[0,0,0,0]),
 ('solid',mask('1111','1111','1111','1111'),[0,0,0,0]),
 ('two_branches',mask('1111','1001','1001','1001'),[1,1,1,1]),
 ('merged_branch',mask('1111','1111','1001','1001'),[1,1,0,0]),
 ('detached',mask('1111','0000','1001','1001'),[0,0,0,0]),
 ('shallow',mask('1111','1001','0000','0000'),[0,0,0,0]),
 ('too_short',mask('1100','1001','1001','1001'),[0,0,0,0]),
 ('diagonal',mask('1111','1001','1010','0000'),[0,1,0,0]),
 ('external_lower_bridge',mask('1111','1001','1001','1111'),[1,1,0,0])]
conditions=[(2,4),(2,8),(3,4),(3,8)]
for name,m,expected in fixtures:
 before=copy.deepcopy(m);got=[]
 for d,c in conditions:
  a=A(m,d,c);assert same(a,B(m,d,c));got.append(a[0])
 assert got==expected and m==before,name
 cases.append(name)
fork=fixtures[2][1];assert A(fork,3,4)[1]==[[0,0,4,[[4,8,12],[7,11,15]]]]
cases.append('exact_original_cell_branch_membership')
for n,m,d,c in [('empty',[],2,4),('zero_width',[[]],2,4),('ragged',[[1],[1,0]],2,4),
 ('bool',[[True]],2,4),('float',[[1.0]],2,4),('nonbinary',[[2]],2,4),('tuple',[(1,)],2,4),
 ('wide',[[0]*17],2,4),('tall',[[0]for _ in range(17)],2,4),('depth_bool',[[0]],True,4),
 ('depth1',[[0]],1,4),('connectivity_bool',[[0]],2,True),('connectivity6',[[0]],2,6)]:
 for fn in [A,B]:
  try:fn(m,d,c)
  except ValueError:pass
  else:raise AssertionError(n)
 cases.append('refuse_'+n)
table=bytearray()
for n in range(512):
 m=[[(n>>(y*3+x))&1 for x in range(3)]for y in range(3)]
 for d,c in conditions:
  a=A(m,d,c);assert same(a,B(m,d,c));table.append(a[0])
assert same(SA(bytes(table),3,3),SB(bytes(table),3,3));cases.append('all512three_by_three_masks_all4conditions')
stages=[]
for role in ['A','B']:
 out=Q+'/fresh_'+role;cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E912_worker.py',role,'qualification3',out]
 s=io.owned(cmd,Q+'/fresh_'+role+'_child',15);io.write(Q+'/fresh_'+role+'_terminal.json',s)
 assert s['returncode']==0 and s['child_ended']and not s['timeout'];stages.append(role)
def payload():
 return [io.local(Q+'/fresh_'+r+'/'+name).read_bytes()for name in ['scores.bin','graph_SHA256.bin']for r in ['A','B']]+[io.read(Q+'/fresh_'+r+'/result.json')for r in ['A','B']]
p=payload();result=audit(*p,3);assert result['primary_prediction_pass']is False
cases.append('fresh_complete_entry_and_valid_negative_primary')
corruptions=[]
def refuse(name,change):
 q=copy.deepcopy(p);change(q)
 try:audit(*q,3)
 except (AssertionError,ValueError,KeyError,TypeError,IndexError):pass
 else:raise AssertionError(name)
 corruptions.append(name)
refuse('short_score',lambda q:q.__setitem__(0,q[0][:-1]))
refuse('changed_score',lambda q:q.__setitem__(0,bytes([q[0][0]^1])+q[0][1:]))
refuse('short_graph',lambda q:q.__setitem__(2,q[2][:-1]))
refuse('changed_graph',lambda q:q.__setitem__(2,b'x'+q[2][1:]))
refuse('changed_summary',lambda q:q[4]['summary'].__setitem__('masks',511))
refuse('bool_count',lambda q:q[4]['summary']['conditions'][0]['edge_counts'].__setitem__('equal',False))
refuse('wrong_condition_order',lambda q:q[4]['summary']['conditions'].reverse())
refuse('prediction_flip',lambda q:q[4]['summary'].__setitem__('primary_prediction_pass',True))
refuse('endpoint',lambda q:q[4]['summary']['conditions'][0].__setitem__('empty_score',1))
refuse('witness_order',lambda q:q[4]['witnesses'].reverse())
refuse('witness_bit',lambda q:q[4]['witnesses'][0]['decrease'].__setitem__('bit',99))
refuse('witness_graph',lambda q:q[4]['witnesses'][0]['decrease'].__setitem__('A_graph',[]))
refuse('maximum_mask',lambda q:q[4]['witnesses'][0]['maximum'].__setitem__('mask_index',0))
refuse('role',lambda q:q[4].__setitem__('role','B'))
refuse('mode',lambda q:q[4].__setitem__('mode','actual4'))
refuse('hash',lambda q:q[4].__setitem__('score_SHA256','0'*64))
refuse('unknown_key',lambda q:q[4].__setitem__('unexpected',True))
refuse('nonfinite_seconds',lambda q:q[4].__setitem__('seconds',float('nan')))
controls=[]
for name,code,limit in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',.1)]:
 s=io.owned([io.WORKER,'-I','-S','-B','-c',code],Q+'/control_'+name,limit);io.write(Q+'/control_'+name+'_terminal.json',s)
 assert s['child_ended']and s['timeout']==(name=='timeout')and(s['returncode']==0)==(name=='success');controls.append(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,
 masks=512,conditions=4,actual_fresh_worker_entry_roles=stages,auditor_corruption_refusals=corruptions,owned_controls=controls,
 full4x4_enumeration_done=False,no_actual_source_native_or_model=True))
print('Joining graph/score/reference/fresh-entry/auditor controls PASS; actual4x4 not run.')
