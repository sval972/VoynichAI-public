from pathlib import Path
import sys,copy,itertools,ast
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1049_io as io
from tools.E1049_model_A import project as A,compute as CA
from tools.E1049_model_B import project as B,compute as CB
from tools.E1049_owned import records,bind
from tools.E1049_driver import run
from tools.E1049_audit import audit,load
from tools.E1049_lifecycle import render,exact_return
from tools.E1039_writer import Writer
from tools.E1039_container import rows as container
ROOT=io.BASE+'/qualification/v1';io.local(ROOT).mkdir(parents=True,exist_ok=False)
def fails(f):
 try:f()
 except Exception:return
 raise AssertionError('owned refusal required')
for path in(R/'tools').glob('*E1049*.py'):ast.parse(path.read_text(encoding='utf8'))
base=bind(ROOT+'/base');checks={};count=0
for writers,labels,alphabet in [(1,2,range(1,6)),(2,3,[1,2])]:
 p=copy.deepcopy(base);p.update(expected_writers=writers,expected_labels=labels,expected_records=2*writers*labels,TRAIN_writer_declaration=[dict(writer_number=w,site='UJI')for w in range(writers)])
 for counts in itertools.product(alphabet,repeat=2*writers*labels):
  source=records(counts,writers,labels);projected=A(source,p);assert projected==B(source,p);a=CA(projected,p);assert a==CB(projected,p);s,terms=a;ss={k:Fraction(*v)for k,v in s['sums_of_squares'].items()};grand=Fraction(sum(counts),len(counts));assert ss['total']==sum((y-grand)**2 for y in counts)and sum(ss[k]for k in ['writer','character','interaction','repetition'])==ss['total']and min(ss.values())>=0
  assert ss['repetition']==sum(Fraction((counts[i+1]-counts[i])**2,2)for i in range(0,len(counts),2));count+=1
checks['all_small_assignments']=count
for name,counts,w,c,nonzero in [('constant',[2,2,2,2],1,2,[]),('character',[1,1,2,2],1,2,['character']),('writer',[1,1,1,1,2,2,2,2],2,2,['writer']),('interaction',[1,1,2,2,2,2,1,1],2,2,['interaction']),('repetition',[1,2,1,2],1,2,['repetition']),('combined',[1,1,2,2,1,2,3,4],2,2,['writer','character','interaction','repetition'])]:
 p=copy.deepcopy(base);p.update(expected_writers=w,expected_labels=c,expected_records=2*w*c,TRAIN_writer_declaration=[dict(writer_number=x,site='UJI')for x in range(w)]);s,_=CA(A(records(counts,w,c),p),p);assert sorted(k for k,v in s['sums_of_squares'].items()if k!='total'and v[0])==sorted(nonzero)
 if name=='constant':assert s['shares_of_total']is None and not s['primary']and not s['secondary']
checks['orthogonal_hand_cases']=6
p=copy.deepcopy(base);source=records([1,1,2,2]);mutations=[]
for field,value in [('ordinal',True),('codepoint',True),('codepoint',55296),('codepoint',1114112),('groups',True),('groups',0),('groups',6),('writer',True),('writer',99),('site','UPV'),('repetition',True),('repetition',3),('source_record_SHA256','0'*63),('source_record_SHA256','G'*64)]:
 r=copy.deepcopy(source);r[0][field]=value;mutations.append(r)
r=copy.deepcopy(source);r[0]['EXTRA']=1;mutations.append(r)
for r in mutations:fails(lambda r=r:A(r,p));fails(lambda r=r:B(r,p))
for bad in [source[:-1],source+[source[-1]],[],[source[0],source[0],source[2],source[3]]]:
 for project,comp in [(A,CA),(B,CB)]:fails(lambda bad=bad,project=project,comp=comp:comp(project(bad,p),p))
for comp in [CA,CB]:
 pp=copy.deepcopy(p);pp['logical_term_cap']=12;assert comp(source,pp)is None;pp['logical_term_cap']=13;assert comp(source,pp)is not None
checks['metadata_and_matrix_refusals']=len(mutations)+4
counter=0
def flow(name,problem=None,faults=None):
 global counter
 root=ROOT+'/'+name;prob=bind(root)if problem is None else problem;config=root+'/config.json';io.write(config,dict(problem=prob,**({}if faults is None else dict(faults=faults))));a=run(config,root+'/run',True);io.write(root+'/final.json',a);assert io.read(root+'/final.json')==a and a['all_owned_children_ended'];counter+=1;return a,prob,root
good,gp,groot=flow('good');assert good['P0']=='PASS_SCOPED_PROVENANCE'and good['prediction_pass']is True and good['secondary_prediction_pass']is False
low=bind(ROOT+'/cap');low['logical_term_cap']=12;a,_,_=flow('cap',low);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='CENSORED_LOGICAL_TERMS'and a['projection']is None
constant=bind(ROOT+'/constant',counts=[2,2,2,2]);a,_,_=flow('constant',constant);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']['shares_of_total']is None and a['prediction_pass']is False
bad=copy.deepcopy(source);bad[0]['groups']=True;prob=bind(ROOT+'/refused',source=bad);a,_,_=flow('refused',prob);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='NOT_READY_SOURCE_CONTRACT'and a['projection']is None
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']:
  a,_,_=flow(role+'_'+fault,faults={role:fault});assert a['P0']!='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None
checks['fresh_driver_cases']=counter
values=[io.read(x['result'])for x in good['actors']];tables={n:load(d,gp,groot+'/run')for n,d in values[0]['ledgers'].items()}
for index in range(7):
 root=ROOT+'/forged'+str(index);io.local(root).mkdir();v=copy.deepcopy(values);t=copy.deepcopy(tables)
 if index==0:t['contributions'][0]['squared_deviation'][1]=0
 elif index==1:t['contributions'][0]['identity']=[99]
 elif index==2:t['contributions'][0]['squared_deviation'][0]=True
 elif index==3:t['contributions'].pop()
 elif index==4:t['source'][0]['groups']=2
 elif index==5:v[0]['projection']['scaled_sums_of_squares']['character']+=1;v[1]['projection']=copy.deepcopy(v[0]['projection'])
 else:t['contributions']=[t['contributions'][0]]+t['contributions']
 for value in v:
  value['ledgers']={}
  for name,table in t.items():
   path=root+'/'+value['role']+'_'+name+'.jsonl.gz';writer=Writer(path,gp)
   for row in table:writer.add(row)
   receipt=writer.receipt();rp=path+'_receipt.json';io.write(rp,receipt);value['ledgers'][name]=dict(path=path,receipt=rp,receipt_SHA256=io.sha(rp))
 fails(lambda:audit(v,gp,root))
checks['consistent_full_ledger_forgeries_refused']=7
raw=render(good);assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw)
for value in [dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=1,output=raw.decode()),dict(exit_code=0,output='')]:fails(lambda value=value:exact_return(value,raw))
largest=copy.deepcopy(good);s=largest['projection'];maximum=2**63-1
for key,value in list(s.items()):
 if type(value)is int:s[key]=maximum
s['scaled_sums_of_squares']={k:maximum for k in s['scaled_sums_of_squares']};s['sums_of_squares']={k:[maximum,maximum]for k in s['sums_of_squares']};s['shares_of_total']={k:[maximum,maximum]for k in ['writer','character','interaction','repetition']};checks['conservative_aggregate_bound_bytes']=len(render(largest))
for role in ['A','B']:
 d=gp['inputs'][role];raw=io.local(d['path']).read_bytes();receipt=io.read(d['receipt'])
 for name,body in [('trailing',raw+b'OWNED'),('truncated',raw[:-1])]:
  path=ROOT+'/'+role+'_'+name+'.bin';io.local(path).open('xb').write(body);r=copy.deepcopy(receipt);r.update(compressed_bytes=len(body),compressed_SHA256=io.sha(path));fails(lambda path=path,r=r:list(container(path,r,gp['container_limits'])))
checks['container_trailing_and_truncation_refusals']=4
controls=io.BASE+'/source_free_controls.json';io.write(controls,dict(utc=io.now(),status='PASS',checks=checks,owned_only=True,actual_source_decompositions=0))
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1049*.py')]+[p.relative_to(R).as_posix()for p in io.local(ROOT).rglob('*')if p.is_file()]+[controls,io.REG,io.SPEC,'experiments/E1049_CROSSED_GROUP_VARIATION_PROTOCOL.md','reports/E1049_SOURCE_FREE_DECOMPOSITION_ARGUMENT.md'];io.write('data/metadata/E1049_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,bindings={p:io.sha(p)for p in sorted(set(paths))},actual_source_decomposition_runs=0));print('E1049 owned exact orthogonality/metadata/ledger/process/whole-return qualification PASS.')
