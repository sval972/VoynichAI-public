from pathlib import Path
import sys,copy,itertools,ast
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1050_io as io
from tools.E1050_model_A import project as A,compute as CA,components as GA
from tools.E1050_model_B import project as B,compute as CB,components as GB
from tools.E1050_owned import records,bind
from tools.E1050_driver import run
from tools.E1050_audit import audit,load
from tools.E1050_lifecycle import render,exact_return
from tools.E1039_writer import Writer
ROOT=io.BASE+'/qualification/v1';io.local(ROOT).mkdir(parents=True,exist_ok=False)
def fails(f):
 try:f()
 except Exception:return
 raise AssertionError('owned refusal required')
for path in(R/'tools').glob('*E1050*.py'):ast.parse(path.read_text(encoding='utf8'))
base=bind(ROOT+'/base');checks={};p=copy.deepcopy(base);p.update(expected_writers=2,expected_records=8,TRAIN_writer_declaration=[dict(writer_number=w,site='UJI')for w in [0,1]]);original=records([1]*8,writers=2)
for order in itertools.permutations(range(8)):
 source=[dict(original[j],ordinal=i)for i,j in enumerate(order)];projected=A(source,p);assert projected==B(source,p);a=CA(projected,p);assert a==CB(projected,p);s,ledger=a;assert s['rank_assignments']==8 and s['sessions']==4 and s['incidence_edges']in [2,4]and s['connected_components']in [1,2]and s['primary']==(s['incidence_edges']==2)
checks['all_eight_record_interleavings']=40320
def matrix_rank(matrix,columns):
 a=[[Fraction(v)for v in row]for row in matrix];rank=0
 for col in range(columns):
  pivot=next((i for i in range(rank,len(a))if a[i][col]),None)
  if pivot is None:continue
  a[rank],a[pivot]=a[pivot],a[rank];v=a[rank][col];a[rank]=[x/v for x in a[rank]]
  for i in range(len(a)):
   if i!=rank:
    v=a[i][col];a[i]=[x-v*y for x,y in zip(a[i],a[rank])]
  rank+=1
 return rank
graphs=0
for size in [1,2,3]:
 all_edges=list(itertools.product(range(size),repeat=2))
 for mask in range(1<<len(all_edges)):
  edges=[e for j,e in enumerate(all_edges)if mask>>j&1]
  if set(a for a,b in edges)!=set(range(size))or set(b for a,b in edges)!=set(range(size)):continue
  a=GA(size,edges);assert a==GB(size,edges);matrix=[]
  for x,y in edges:row=[0]*(2*size);row[x]=row[size+y]=1;matrix.append(row)
  assert 2*size-matrix_rank(matrix,2*size)==len(a);graphs+=1
checks['all_small_edge_cover_graphs_exact_matrix_rank']=graphs
p=copy.deepcopy(base);source=records([1,1,2,2]);positive=CA(source,p);assert positive==CB(source,p)and positive[0]['primary']and positive[0]['secondary'];negative=[dict(source[j],ordinal=i)for i,j in enumerate([0,3,2,1])];n=CA(negative,p);assert n==CB(negative,p)and not n[0]['primary']and not n[0]['secondary']
changed=[dict(r,groups=5-r['groups']+1)for r in source];assert CA(changed,p)==positive and CB(changed,p)==positive
for comp in [CA,CB]:
 lower=copy.deepcopy(p);lower['logical_term_cap']=9;assert comp(source,lower)is None;lower['logical_term_cap']=10;assert comp(source,lower)is not None
for r in [dict(source[0],ordinal=True),dict(source[0],groups=True),dict(source[0],writer=99),dict(source[0],site='UPV'),dict(source[0],repetition=True),dict(source[0],codepoint=55296),dict(source[0],source_record_SHA256='x'*64)]:
 bad=[r]+source[1:];fails(lambda bad=bad:A(bad,p));fails(lambda bad=bad:B(bad,p))
for bad in [source[:-1],[],source+[source[-1]],[source[0],source[0],source[2],source[3]]]:
 for proj,comp in [(A,CA),(B,CB)]:fails(lambda bad=bad,proj=proj,comp=comp:comp(proj(bad,p),p))
checks['hand_predictions_counts_irrelevant_cap_metadata']=18
counter=0
def flow(name,problem=None,faults=None):
 global counter
 root=ROOT+'/'+name;prob=bind(root)if problem is None else problem;config=root+'/config.json';io.write(config,dict(problem=prob,**({}if faults is None else dict(faults=faults))));a=run(config,root+'/run',True);io.write(root+'/final.json',a);assert io.read(root+'/final.json')==a and a['all_owned_children_ended'];counter+=1;return a,prob,root
good,gp,groot=flow('good');assert good['P0']=='PASS_SCOPED_PROVENANCE'and good['prediction_pass']and good['secondary_prediction_pass']
low=bind(ROOT+'/cap');low['logical_term_cap']=9;a,_,_=flow('cap',low);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='CENSORED_LOGICAL_TERMS'and a['projection']is None
prob=bind(ROOT+'/negative',source=negative);a,_,_=flow('negative',prob);assert a['P0']=='PASS_SCOPED_PROVENANCE'and not a['prediction_pass']and not a['secondary_prediction_pass']
bad=copy.deepcopy(source);bad[0]['groups']=True;prob=bind(ROOT+'/refused',source=bad);a,_,_=flow('refused',prob);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='NOT_READY_SOURCE_CONTRACT'and a['projection']is None
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']:
  a,_,_=flow(role+'_'+fault,faults={role:fault});assert a['P0']!='PASS_SCOPED_PROVENANCE'and a['projection']is None
checks['fresh_driver_cases']=counter
values=[io.read(x['result'])for x in good['actors']];tables={n:load(d,gp,groot+'/run')for n,d in values[0]['ledgers'].items()}
for index in range(8):
 root=ROOT+'/forged'+str(index);io.local(root).mkdir();v=copy.deepcopy(values);t=copy.deepcopy(tables)
 if index==0:t['contributions'][0]['rank']=1
 elif index==1:t['contributions'][0]['rank']=False
 elif index==2:t['contributions'][4]['ordinals'].reverse()
 elif index==3:t['contributions'][6]['ordinals'].append(0)
 elif index==4:t['contributions'][-1]['vertices'].append(0)
 elif index==5:t['contributions'][-1]['edge_indices']=[]
 elif index==6:v[0]['projection']['additional_unidentified_contrasts']+=1;v[1]['projection']=copy.deepcopy(v[0]['projection'])
 else:t['source'][0]['codepoint']=66
 for value in v:
  value['ledgers']={}
  for name,table in t.items():
   path=root+'/'+value['role']+'_'+name+'.jsonl.gz';writer=Writer(path,gp)
   for row in table:writer.add(row)
   rec=writer.receipt();rp=path+'_receipt.json';io.write(rp,rec);value['ledgers'][name]=dict(path=path,receipt=rp,receipt_SHA256=io.sha(rp))
 fails(lambda:audit(v,gp,root))
checks['consistent_membership_summary_forgeries_refused']=8
raw=render(good);assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw)
for value in [dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=1,output=raw.decode())]:fails(lambda value=value:exact_return(value,raw))
big=copy.deepcopy(good)
for k,v in list(big['projection'].items()):
 if type(v)is int:big['projection'][k]=2**63-1
checks['conservative_aggregate_bound_bytes']=len(render(big));controls=io.BASE+'/source_free_controls.json';io.write(controls,dict(utc=io.now(),status='PASS',checks=checks,owned_only=True,actual_source_rank_runs=0))
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1050*.py')]+[p.relative_to(R).as_posix()for p in io.local(ROOT).rglob('*')if p.is_file()]+[controls,io.REG,io.SPEC,'tools/E1049_model_A.py','tools/E1049_model_B.py','experiments/E1050_LABEL_RANK_IDENTIFIABILITY_PROTOCOL.md','reports/E1050_SOURCE_FREE_IDENTIFIABILITY_ARGUMENT.md'];io.write('data/metadata/E1050_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,bindings={p:io.sha(p)for p in sorted(set(paths))},actual_source_rank_derivation_runs=0));print('E1050 owned rank/incidence/graph-nullity/process/full-return qualification PASS.')
