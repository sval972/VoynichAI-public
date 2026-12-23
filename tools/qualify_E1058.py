from pathlib import Path
import sys,json,itertools,copy
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1058_io as io
from tools.E1058_algebra_A import rref,null,calculate as calcA
from tools.E1058_algebra_B import echelon,nullspace,calculate as calcB
from tools.E1058_selector_A import select as selectA
from tools.E1058_selector_B import select as selectB
from tools.E1058_driver import run,certificate
s=io.read(io.SPEC);Q=io.BASE+'/qualification/v1';io.local(Q).mkdir(parents=True,exist_ok=False);checks=[];records=io.local(Q+'/matrix_cases.jsonl').open('x',encoding='ascii',newline='\n')

def check(name,condition):
 assert condition,name
 checks.append(name)

def determinant(a):
 n=len(a)
 if n==0:return Fraction(1)
 total=Fraction(0)
 for p in itertools.permutations(range(n)):
  sign=(-1)**sum(p[i]>p[j]for i in range(n)for j in range(i+1,n));v=Fraction(sign)
  for i,j in enumerate(p):v*=a[i][j]
  total+=v
 return total

def minor_rank(a,n):
 for size in range(min(len(a),n),0,-1):
  for rr in itertools.combinations(range(len(a)),size):
   for cc in itertools.combinations(range(n),size):
    if determinant([[a[i][j]for j in cc]for i in rr])!=0:return size
 return 0

def matrix_case(a,n):
 ra=len(rref(a,n)[1]);rb=len(echelon(a,n)[1]);wanted=minor_rank(a,n);na=null(a,n);nb=nullspace(a,n);record=dict(rows=[[[Fraction(x).numerator,Fraction(x).denominator]for x in row]for row in a],width=n,rank=wanted,nullspace=[[[x.numerator,x.denominator]for x in row]for row in na]);records.write(json.dumps(record,separators=(',',':'))+'\n');check('matrix_'+str(len(checks)),ra==rb==wanted and na==nb and len(na)==n-wanted and len(echelon(na,n)[1])==len(na)and all(sum(Fraction(x)*y for x,y in zip(row,v))==0 for row in a for v in na))
for m in range(1,4):
 for n in range(1,4):
  for flat in itertools.product([0,1],repeat=m*n):matrix_case([list(flat[i*n:(i+1)*n])for i in range(m)],n)
for n in range(5):matrix_case([],n);matrix_case([[0]*n for _ in range(2)],n)
for i in range(24):
 n=2+i%3;m=1+i%4;matrix_case([[Fraction(((i+1)*(j+2)*(k+3))%9-4,1+(i+j+k)%3)for k in range(n)]for j in range(m)],n)
records.close()

split=Q+'/owned_split.json';io.write(split,{'G0':{'split':'train'},'G3':{'split':'train'},'G1':{'split':'validation'},'G2':{'split':'test'}});profiles=list(itertools.product(*(s['levels'][f]for f in ['H','L','I'])))
def source(occupied):
 cells=[]
 for i,p in enumerate(profiles):
  groups=['G0']if occupied(i,p)else[];cells.append(dict(zip(['H','L','I'],p))|dict(groups=groups,folio_groups=len(groups),fold_groups={str(k):groups[:]if k==0 else[]for k in range(5)},loci=0,pages=0,characters=0,tokens=0))
 return dict(cells=cells,comparisons=[],coverage={},support=dict(groups=['G0']if any(c['groups']for c in cells)else[]))
sources=[]
def selector_case(name,v,valid=True,raw=None):
 path=Q+'/source_'+str(len(sources))+'.json'
 if raw is None:io.write(path,v)
 else:io.local(path).open('xb').write(raw)
 values=[]
 for fn in [selectA,selectB]:
  try:value=fn(path,split,s['levels'])
  except Exception:value=None
  values.append(value)
 check(name,(values[0]==values[1])and((values[0]is not None)is valid));sources.append((name,path,valid));return values[0]
full=source(lambda i,p:True);empty=source(lambda i,p:False);two=source(lambda i,p:p in [('1','<missing>','A'),('2','<missing>','A')]);one=source(lambda i,p:i==0)
for name,v,rank in [('full',full,14),('empty',empty,0),('two_profiles',two,2),('one_profile',one,1)]:
 selected=selector_case(name,v);a=calcA(selected,s['levels']);b=calcB(selected,s['levels']);check('complete_algebra_'+name,a==b and a['rank']==rank and certificate(a));check('estimability_'+name,sum(x['estimable']for x in a['contrasts'])==(41 if name=='full'else 1 if name=='two_profiles'else 0));work=[[int(c in [f+':'+x for f,x in zip(['H','L','I'],p['profile'])])for c in a['columns']]for p in selected if p['groups']]
 for step in a['lexicographic_completion']:
  work.append([int(c in [f+':'+x for f,x in zip(['H','L','I'],step['profile'])])for c in a['columns']]);check('completion_transition_'+name+str(len(work)),len(rref(work,16)[1])==step['rank_after']==len(echelon(work,16)[1]))
ignored=copy.deepcopy(one);ignored['cells'][0]['characters']='OWNED_SOURCE_CANARY_NOT_PUBLIC';selector_case('ignored_response_value',ignored)
mutations=[]
def add(name,change):
 v=copy.deepcopy(one);change(v);mutations.append((name,v))
add('extra_root',lambda v:v.update(unknown=1));add('missing_root',lambda v:v.pop('coverage'));add('missing_cell',lambda v:v['cells'].pop());add('extra_cell_field',lambda v:v['cells'][0].update(unknown=1));add('missing_cell_field',lambda v:v['cells'][0].pop('H'));add('wrong_state',lambda v:v['cells'][0].update(H='6'));add('duplicate_profile',lambda v:v['cells'].__setitem__(1,copy.deepcopy(v['cells'][0])));add('wrong_profile_order',lambda v:v['cells'].reverse());add('bool_count',lambda v:v['cells'][0].update(folio_groups=True));add('wrong_count',lambda v:v['cells'][0].update(folio_groups=2));add('duplicate_group',lambda v:v['cells'][0].update(groups=['G0','G0'],folio_groups=2));add('unsorted_groups',lambda v:v['cells'][0].update(groups=['G3','G0'],folio_groups=2));add('validation_group',lambda v:v['cells'][0].update(groups=['G1']));add('test_group',lambda v:v['cells'][0].update(groups=['G2']));add('unknown_group',lambda v:v['cells'][0].update(groups=['UNKNOWN']));add('nonlist_groups',lambda v:v['cells'][0].update(groups='G0'));add('extra_fold',lambda v:v['cells'][0]['fold_groups'].update({'5':[]}));add('missing_fold',lambda v:v['cells'][0]['fold_groups'].pop('4'));add('duplicate_fold_member',lambda v:v['cells'][0]['fold_groups'].update({'1':['G0']}));add('missing_partition',lambda v:v['cells'][0]['fold_groups'].update({'0':[]}));add('support_union',lambda v:v['support'].update(groups=[]));add('surrogate_ignored_field',lambda v:v['cells'][0].update(characters='\ud800'))
v=copy.deepcopy(two);target=next(c for c in v['cells']if c['H']=='2'and c['groups']);target['fold_groups']['0']=[];target['fold_groups']['1']=['G0'];mutations.append(('cross_cell_fold_conflict',v))
for name,v in mutations:selector_case(name,v,False)
raw=json.dumps(one).encode('ascii')
for name,value in [('duplicate_JSON_key',raw.replace(b'"H": "1"',b'"H": "1", "H": "1"',1)),('invalid_UTF8',raw+b'\xff'),('trailing_JSON',raw+b'{}'),('nonfinite_ignored_field',raw.replace(b'"characters": 0',b'"characters": NaN',1))]:selector_case(name,None,False,value)

def config(path,stem,faults=None):
 p=stem+'_config.json';io.write(p,dict(sources=[dict(path=path,bytes=io.local(path).stat().st_size,SHA256=io.sha(path))],split=dict(path=split,bytes=io.local(split).stat().st_size,SHA256=io.sha(split)),faults=faults or {}));return p
def flow(name,path,valid,faults=None):
 stem=Q+'/flow_'+str(len(checks));p=config(path,stem,faults);a=run(p,stem,True);io.write(stem+'_audit.json',a)
 if faults:
  fault=list(faults.values())[0];ok=a['status']=='WITNESS_DISAGREEMENT'and a['primary']is None if fault=='disagreement'else a['P0']!='PASS_SCOPED_PROVENANCE'
 else:ok=a['P0']=='PASS_SCOPED_PROVENANCE'and a['status']==('EXACT_METADATA_DESIGNS_AGREED'if valid else'INPUT_CONTRACT_REFUSAL')and a['source_identity_after']and a['all_owned_children_ended']
 check('flow_'+name,ok);return a
for name,path,valid in sources:flow(name,path,valid)
positive=None
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation','wrong_pid']:
  path=Q+'/fault_'+role+'_'+fault+'.json';io.write(path,full);flow(role+'_'+fault,path,True,{role:fault})
for change in ['oversize','false_size','false_hash','outside_owned','duplicate_sources','protected_split']:
 path=sources[0][1];stem=Q+'/invalid_'+change;p=config(path,stem);c=io.read(p)
 if change=='oversize':c['sources'][0]['bytes']=s['input_file_cap']+1
 elif change=='false_size':c['sources'][0]['bytes']+=1
 elif change=='false_hash':c['sources'][0]['SHA256']='0'*64
 elif change=='outside_owned':c['sources'][0]['path']='results/E007/v1/ZL_strict-v1.json'
 elif change=='duplicate_sources':c['sources'].append(c['sources'][0])
 else:c['split']['path']='data/metadata/folio_split.json'
 try:io.validate(c,True);ok=False
 except Exception:ok=True
 check('config_refusal_'+change,ok)
selected=selectA(sources[0][1],split,s['levels']);design=calcA(selected,s['levels']);payload=dict(P0='PASS_SCOPED_PROVENANCE',status='EXACT_METADATA_DESIGNS_AGREED',primary=False,projection=[dict(view='OWNED',design=design)]);raw=io.render(payload);check('public_canary_and_rows_absent',b'OWNED_SOURCE_CANARY'not in raw and b'G0'not in raw and b'canonical_nullspace'not in raw and len(raw)<=2048);ret=dict(exit_code=0,output=raw.decode());check('exact_return',io.exact_return(ret,raw))
for change in [dict(exit_code=1),dict(output=raw.decode()[:-1]),dict(session_id=3)]:
 try:io.exact_return(dict(ret,**change),raw);ok=False
 except Exception:ok=True
 check('refused_receipt_'+str(list(change)),ok)
none=io.render(dict(P0='PASS_SCOPED_PROVENANCE',status='INPUT_CONTRACT_REFUSAL',primary=None,projection=None));check('unassessed_summary',b'"views":null'in none and b'"primary":null'in none)
io.storage();paths=[p.relative_to(R).as_posix()for p in io.local(Q).rglob('*')if p.is_file()]+[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1058*.py')];io.write('data/metadata/E1058_qualification.json',dict(utc=io.now(),status='PASS',checks=len(checks),cases=checks,bindings={p:io.sha(p)for p in paths},source_free_owned_metadata_only=True,actual_source_analyses=0,all_owned_children_ended=True));print('E1058 exact algebra/selector/full-process qualification PASS; '+str(len(checks))+' checks, no actual source analysis.')
