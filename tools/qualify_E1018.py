from pathlib import Path
import sys,itertools,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1018_io as io
from tools.E1018_domain_A import measure as A
from tools.E1018_domain_B import measure as B
from tools.E1018_data import load,ledger
from tools.E1018_owned import fixture
from tools.E1018_driver import run
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);checks=[];count=0
 values=[[0,1],[-1,1],[1,10**164],[10**64,1]]
 for first,second in itertools.product(values,repeat=2):
  points=[[[0,1],[0,1]], [first,second]]
  for mask in range(512):
   plane=bytes((mask>>i)&1 for i in range(9));a=A(points,3,3,plane);b=B(points,3,3,plane);assert a==b
   assert [e['constant'] for e in a['axes']]==[first[0]==0,second[0]==0]
   pos=[i for i,v in enumerate(plane) if v==0];cols={i%3 for i in pos};rows={i//3 for i in pos};valid=0<len(pos)<9 and len(cols)>1 and len(rows)>1
   assert a['image_domain_valid']==valid and a['model_domain_valid']==(valid and first[0]!=0 and second[0]!=0);count+=1
 checks.append(dict(exact_axis_mask_truth_table=count))
 p=[[[0,1],[-2,1]],[[1,10**164],[7,3]],[[0,1],[-2,1]]];plane=bytes([0,1,1,1,0,1,1,1,1]);a=A(p,3,3,plane)
 for q in [p,list(reversed(p)),p+p]:
  b=A(q,3,3,plane);assert b==B(q,3,3,plane) and b['axes']==a['axes'] and b['image_domain_valid'] is True and b['rows']==len(q)
 checks.append('tiny_positive_extreme_negative_duplicate_order')
 for points,w,h,bits in [([],3,3,plane),([[[0,0],[1,1]]],3,3,plane),([[[2,2],[1,1]]],3,3,plane),(p,3,3,b'\2'*9),(p,3,3,b'\0'*8),(p,0,3,b'')]:
  for measure in [A,B]:
   try:measure(points,w,h,bits);raise RuntimeError('bad owned domain accepted')
   except (AssertionError,ZeroDivisionError):pass
 checks.append('malformed_ratios_dimensions_binary_and_empty_points_refused')
 for variant in ['mixed','varying']:
  c=fixture(root+'/'+variant,52,variant);cp=root+'/'+variant+'/config.json';io.write(cp,c);a=run(cp,root+'/'+variant+'/run',True);io.write(root+'/'+variant+'/audit.json',a)
  assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['complete_domain_ledgers_identical'] is True
  assert a['projection']['pairs']==52 and a['projection']['image_domain_valid']==52
  assert a['prediction_pass']==(variant=='mixed') and a['secondary_prediction_pass']==(variant=='varying');checks.append('full52_'+variant)
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','receipt_missing','receipt_mutation','input_mutation']:
   scope=root+'/process_'+role+'_'+fault;c=fixture(scope,2,'varying');c['faults']={role:fault};cp=scope+'/config.json';io.write(cp,c);a=run(cp,scope+'/run',True);io.write(scope+'/audit.json',a);assert a['prediction_pass'] is None and a['secondary_prediction_pass'] is None and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 # Corrupt retained frame contracts without touching actual sources.
 for fault in ['receipt_rows','receipt_size','receipt_hash','truncated','concatenated','plane_size','plane_hash','missing']:
  scope=root+'/frame_'+fault;c=fixture(scope,1,'varying');d=c['inputs']['A'];e=d['documents'];p=io.local(e['path'])
  if fault.startswith('receipt_'):
   r=io.read(e['receipt']);k={'receipt_rows':'rows','receipt_size':'decoded_bytes','receipt_hash':'decoded_SHA256'}[fault];r[k]=r[k]+1 if type(r[k])is int else '0'*64;io.local(e['receipt']).write_bytes(io.canonical(r))
  elif fault=='truncated':p.write_bytes(p.read_bytes()[:-1])
  elif fault=='concatenated':p.write_bytes(p.read_bytes()*2)
  elif fault=='plane_size':io.local(d['planes'][0]['path']).write_bytes(plane+b'\0')
  elif fault=='plane_hash':io.local(d['planes'][0]['path']).write_bytes(b'\1'*9)
  else:p.unlink()
  try:load(d,1,[3,3]);raise RuntimeError('bad frame accepted')
  except (AssertionError,OSError,ValueError,EOFError):pass
  checks.append(fault)
 paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E1018*.py')]
 io.write('data/metadata/E1018_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_domain_measurements=0,bindings={p:io.sha(p) for p in paths}));print('E1018 qualification PASS:8192 exact truth-table cases, full52fixtures, both-position process and frame controls; no actual domain measurements.')
if __name__=='__main__':main()
