from pathlib import Path
import sys,copy,json,itertools
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1061_io as io
from tools import E1061_model_A as A,E1061_model_B as B
from tools.E1061_driver import run,verify_ledger
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False);checks=0;spec=io.read(io.SPEC)
for p in [F(1,4),F(1,2),F(3,4)]:
 for a1,f1,a2,f2 in itertools.product([F(3,4),F(1)],[F(),F(1,4)],[F(3,4),F(1)],[F(),F(1,4)]):
  x=A.model(p,a1,f1,a2,f2);y=B.model(p,a1,f1,a2,f2);assert x==y and sum(map(F,x['pair_table']))==1;checks+=1
for params in [(F(0),F(3,4),F(1,4),F(3,4),F(1,4)),(F(1),F(3,4),F(1,4),F(3,4),F(1,4)),(F(1,2),F(1,2),F(),F(3,4),F()),(F(1,2),F(3,4),F(1,2),F(3,4),F()),(F(1,2),F(1,4),F(3,4),F(3,4),F()),(F(1,2),1,F(),F(3,4),F())]:
 for mod in [A,B]:
  try:mod.model(*params)
  except Exception:checks+=1
  else:raise AssertionError('invalid model accepted')
actual=A.fixed(spec);assert actual==B.fixed(spec)and actual['primary']is True and actual['prevalence_interval']==['9/34','25/34']and actual['individual_accuracy_interval']==['17/25','1'];checks+=1
assert[w['accuracy']for w in actual['witnesses']]==[['4/5','4/5'],['9/10','29/40'],['197/250','197/250']];checks+=1
assert all(w['pair_table']==spec['pair_table']for w in actual['boundary_witnesses']);checks+=1
for w in actual['witnesses']:
 assert all(F(1,2)<F(w['parameters'][k])<1 for k in ['a1','a2'])and all(0<F(w['parameters'][k])<F(1,2)for k in ['f1','f2']);checks+=1
zero=A.model(F(1,2),F(1),F(),F(1),F());assert zero==B.model(F(1,2),F(1),F(),F(1),F())and zero['truth_positive_posterior']==['0',None,None,'1'];checks+=1
for i in [1,26,27,36,50,64,73,74,99]:
 for j in [1,72,90,100,120,125,136,160,199,200]:
  assert A.candidate(i,j)==B.candidate(i,j);checks+=1
for i,j in [(0,1),(100,1),(1,0),(1,201),(True,1),(1,True),(1.0,2),(2,'1')]:
 for mod in [A,B]:
  try:mod.candidate(i,j)
  except Exception:checks+=1
  else:raise AssertionError('invalid grid selector')
for k,fault in enumerate([None]+[r+':'+f for r in ['A','B']for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']]):
 folder=root+'/flow_'+str(k);io.local(folder).mkdir();c=dict(problem=spec,grid=dict(i=[27,36,50,73],j=[72,120,125,160]))
 if fault:r,f=fault.split(':');c['faults']={r:f}
 path=folder+'/config.json';io.write(path,c);out=run(path,folder+'/run',True);assert out['all_owned_children_ended']
 if fault:assert out['P0']!='PASS_SCOPED_PROVENANCE'
 else:assert out['P0']=='PASS_SCOPED_PROVENANCE'and out['projection']['candidate_count']==16 and out['prediction_pass']is True
 checks+=1
normal=root+'/flow_0/run/A_ledger.jsonl';raw=io.local(normal).read_bytes();c=io.read(root+'/flow_0/config.json');p=io.read(root+'/flow_0/run/A.json')['projection'];lines=raw.splitlines(keepends=True)
for name,body in [('missing',b''.join(lines[:-1])),('duplicate',lines[0]+raw),('reordered',lines[1]+lines[0]+b''.join(lines[2:])),('bad_type',raw.replace(b'"i":27',b'"i":true',1))]:
 path=root+'/ledger_'+name+'.jsonl';io.local(path).open('xb').write(body)
 try:verify_ledger(path,c,p)
 except Exception:checks+=1
 else:raise AssertionError('ledger order/completeness accepted')
from tools.E1061_lifecycle import exact_return,render
raw=b'OWNED WHOLE ASCII\n'
for v,expected in [(dict(exit_code=0,output=raw.decode()),True),(dict(exit_code=1,output=raw.decode()),False),(dict(exit_code=True,output=raw.decode()),False),(dict(exit_code=0,output=raw.decode()[:-1]),False),(dict(exit_code=0,output=raw.decode(),session_id=1),False)]:assert exact_return(v,raw)is expected;checks+=1
fake=dict(P0='PASS_SCOPED_PROVENANCE',P1='OWNED',prediction_pass=True,complete_ledgers_identical=True,projection=actual);assert len(render(fake))<=4096;checks+=1
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1061*')if p.is_file()and p.suffix=='.py'];paths+=['tools/E1010_process_tree_v2.py','data/metadata/E1061_input_spec.json','experiments/E1061_ANALYTIC_CALIBRATION_PROOF.md'];io.write('data/metadata/E1061_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_reviewer_data_used=False,actual_full_grid_runs=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1061 owned exact-model/zero-event/range/grid/process/ledger qualification PASS; no actual reader data.')
