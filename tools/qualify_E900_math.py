from pathlib import Path
import sys,copy,struct
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,local,now
from tools.E900_contract import profile,plan,compare,REQUIRED
from tools.E900_reference import compare as reference
B='results/E900/v1';local(B).mkdir(parents=True,exist_ok=True);cfg=read('data/metadata/E900_worker_runtime_profile.json');profile(cfg);cases=1
for key in REQUIRED:
 v=copy.deepcopy(cfg);v.pop(key)
 try:profile(v)
 except ValueError:pass
 else:raise AssertionError(('missing production key',key))
 cases+=1
for role in ['producer','reference']:
 v=read('data/metadata/E900_'+role+'_input_plan.json');assert plan(v,role,R)
 for mode in ['slot','duplicate_path','missing_item','extra_field','wrong_bytes','old_result_path','bad_SHA']:
  x=copy.deepcopy(v)
  if mode=='slot':x['items'][0]['slot']=True
  if mode=='duplicate_path':x['items'][1]['path']=x['items'][0]['path']
  if mode=='missing_item':x['items'].pop()
  if mode=='extra_field':x['items'][0]['plant_name']='NOT_ALLOWED'
  if mode=='wrong_bytes':x['items'][0]['bytes']=602111
  if mode=='old_result_path':x['items'][0]['path']='results/E893/v1/run/producer_artifacts/tensor_00.f32'
  if mode=='bad_SHA':x['items'][0]['SHA256']='x'*64
  try:plan(x,role,R)
  except ValueError:pass
  else:raise AssertionError(('bad production plan',mode))
  cases+=1
rows=[struct.pack('<512f',*[((i+1)/16)*(j+1)for j in range(512)])for i in range(8)];baseline=b''.join(rows)
for order in [list(range(8)),[7,6,5,4,3,2,1,0],[4,0,5,1,6,2,7,3]]:
 raw=b''.join(rows[i]for i in order);a=compare(raw,baseline,order);assert a==reference(raw,baseline,order)and a['all_bitwise_identical'];cases+=1
 for kind in ['wrong_order','small_change','agreed_wrong']:
  changed=raw;ord2=order
  if kind=='wrong_order':ord2=order[1:]+order[:1]
  if kind=='small_change':changed=struct.pack('<I',struct.unpack('<I',raw[:4])[0]+1)+raw[4:]
  if kind=='agreed_wrong':changed=rows[0]*8
  a=compare(changed,baseline,ord2);assert a==reference(changed,baseline,ord2)and not a['all_bitwise_identical'];cases+=1
zero=bytearray(baseline);zero[:4]=struct.pack('<f',0.0);minus=bytearray(zero);minus[:4]=struct.pack('<f',-0.0);v=compare(bytes(minus),bytes(zero),list(range(8)));assert v==reference(bytes(minus),bytes(zero),list(range(8)))and v['diagnostic_F64_maxabs']==0 and not v['all_bitwise_identical'];cases+=1
bad=[(baseline[:-1],baseline,list(range(8))),(baseline,baseline,[0]*8),(struct.pack('<f',float('nan'))+baseline[4:],baseline,list(range(8))),(struct.pack('<512f',*[0.0]*512)+baseline[2048:],baseline,list(range(8)))]
for a,b,o in bad:
 for fn in [compare,reference]:
  try:fn(a,b,o)
  except ValueError:pass
  else:raise AssertionError('invalid features accepted')
 cases+=1
write(B+'/qualification_math.json',dict(utc=now(),status='PASS',case_count=cases,actual_production_schema_directly_tested=True,signed_zero_not_rescued_by_numeric_equality=True,bit_mismatch_not_rescued=True,no_actual_weights_inputs_or_features_decoded=True))
print('E900 source-free production-schema/permutation/bit-identity qualification PASS')
