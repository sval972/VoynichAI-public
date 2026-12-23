from pathlib import Path
import sys,copy,itertools,json,hashlib,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1048_io as io
from tools.E1048_model_A import project as A,compute as CA
from tools.E1048_model_B import project as B,compute as CB
from tools.E1048_owned import records,bind
from tools.E1048_summary import summarize
from tools.E1048_driver import run
from tools.E1048_audit import audit,load
from tools.E1048_lifecycle import render,exact_return
from tools.E1039_writer import Writer
ROOT=io.BASE+'/qualification/v1';io.local(ROOT).mkdir(parents=True,exist_ok=False)
def fails(f):
 try:f()
 except Exception:return
 raise AssertionError('owned refusal required')
checks={}
for path in(R/'tools').glob('*E1048*.py'):ast.parse(path.read_text(encoding='utf8'))
base=bind(ROOT+'/base');p=copy.deepcopy(base)
for writers,labels,alphabet in [(1,2,range(1,6)),(2,3,[1,2])]:
 for counts in itertools.product(alphabet,repeat=2*writers*labels):
  p.update(expected_writers=writers,expected_labels=labels,expected_records=writers*labels*2,TRAIN_writer_declaration=[dict(writer_number=w,site='UJI')for w in range(writers)]);source=records(counts,writers,labels);left=A(source,p);assert left==B(source,p);a=CA(left,p);assert a==CB(left,p);m,c=a;s=summarize(left,m,c,p)
  matched=sum(counts[2*k]==counts[2*k+1]for k in range(writers*labels));control=sum(counts[2*(w*labels+x)]==counts[2*(w*labels+y)+1]for w in range(writers)for x in range(labels)for y in range(labels)if x!=y)
  assert s['matched_equal']==matched and s['control_equal']==control and s['matched_pairs']==writers*labels and s['control_pairs']==writers*labels*(labels-1)and s['primary']==(matched<writers*labels)and s['secondary']==(matched*(labels-1)>control)
checks['all_small_count_assignments']=5**4+2**12
p=copy.deepcopy(base)
for counts,expected in [((1,1,1,1),(False,False)),((1,1,2,2),(False,True)),((1,2,2,1),(True,False))]:
 a=CA(A(records(counts),p),p);s=summarize(A(records(counts),p),*a,p);assert(s['primary'],s['secondary'])==expected
p3=copy.deepcopy(p);p3.update(expected_labels=3,expected_records=6);r3=records([1,1,2,2,3,2],labels=3);s=summarize(A(r3,p3),*CA(A(r3,p3),p3),p3);assert s['primary']and s['secondary']
checks['hand_prediction_combinations']=4
source=records([1,1,2,2]);mutations=[]
for field,value in [('stroke_count',True),('stroke_count',0),('stroke_count',6),('stroke_count_lexeme','1x'),('stroke_count_lexeme','+1'),('stroke_count_lexeme','\u0661'),('stroke_count_lexeme','2'),('strokes',[])]:
 r=copy.deepcopy(source);r[0][field]=value;mutations.append(r)
for field,value in [('role','tst'),('repetition',True),('repetition',3),('writer_number',True),('writer_number',99),('site','UPV'),('codepoint',True),('codepoint',66),('character','AB'),('character','\ud800'),('UTF8_hex','00')]:
 r=copy.deepcopy(source);r[0]['header'][field]=value;mutations.append(r)
for r in mutations:fails(lambda r=r:A(r,p));fails(lambda r=r:B(r,p))
for bad in [source[:-1],source+[copy.deepcopy(source[-1])],[],[source[0],source[0],source[2],source[3]]]:
 for proj,comp in [(A,CA),(B,CB)]:fails(lambda bad=bad,proj=proj,comp=comp:comp(proj(bad,p),p))
projected=A(source,p);duplicate=copy.deepcopy(projected);duplicate[1]=copy.deepcopy(duplicate[0])
for comp in [CA,CB]:fails(lambda comp=comp:comp(duplicate,p))
reordered=copy.deepcopy(source[::-1])
for i,r in enumerate(reordered):r['ordinal']=i
assert summarize(A(reordered,p),*CA(A(reordered,p),p),p)==summarize(projected,*CA(projected,p),p)
for comp in [CA,CB]:
 lower=copy.deepcopy(p);lower['logical_pair_cap']=3;assert comp(projected,lower)is None
 exact=copy.deepcopy(p);exact['logical_pair_cap']=4;assert comp(projected,exact)is not None
checks['metadata_mutation_and_matrix_cases']=len(mutations)+7
counter=0
def flow(name,problem=None,faults=None):
 global counter
 root=ROOT+'/'+name;prob=bind(root)if problem is None else problem;config=root+'/config.json';io.write(config,dict(problem=prob,**({}if faults is None else dict(faults=faults))));a=run(config,root+'/run',True);io.write(root+'/final.json',a);assert io.read(root+'/final.json')==a and a['all_owned_children_ended'];counter+=1;return a,prob,root
good,gp,groot=flow('good');assert good['P0']=='PASS_SCOPED_PROVENANCE'and good['prediction_pass']is False and good['secondary_prediction_pass']is True
low=bind(ROOT+'/cap');low['logical_pair_cap']=3;a,_,_=flow('cap',low);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='CENSORED_LOGICAL_PAIRS'and a['prediction_pass']is None
bad=records([1,1,2,2]);bad[0]['header']['role']='tst';prob=bind(ROOT+'/refused',source=bad);a,_,_=flow('refused',prob);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='NOT_READY_SOURCE_CONTRACT'and a['projection']is None
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']:
  a,_,_=flow(role+'_'+fault,faults={role:fault});assert a['P0']!='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None
checks['fresh_driver_cases']=counter
original_values=[io.read(x['result'])for x in good['actors']];tables={n:load(d,gp,groot+'/run')for n,d in original_values[0]['ledgers'].items()}
for index in range(7):
 root=ROOT+'/forged'+str(index);io.local(root).mkdir();v=copy.deepcopy(original_values);t=copy.deepcopy(tables)
 if index==0:t['matched'][0]['ordinals'][1]=t['matched'][0]['ordinals'][0]
 elif index==1:t['controls'][0]['buckets'][0][0].append(0)
 elif index==2:t['controls'][0]['matrix'][0]=True
 elif index==3:t['matched'][0]['equal']=1
 elif index==4:t['source'][0]['groups']=2
 elif index==5:v[0]['projection']['exact_rate_cross_product_margin']+=1;v[1]['projection']=copy.deepcopy(v[0]['projection'])
 else:t['controls'][0]['matrix'][0]+=1
 for value in v:
  value['ledgers']={}
  for name,table in t.items():
   path=root+'/'+value['role']+'_'+name+'.jsonl.gz';writer=Writer(path,gp)
   for row in table:writer.add(row)
   receipt=writer.receipt();rp=path+'_receipt.json';io.write(rp,receipt);value['ledgers'][name]=dict(path=path,receipt=rp,receipt_SHA256=io.sha(rp))
 fails(lambda:audit(v,gp,root))
checks['both_ledgers_consistently_forged_refusals']=7
raw=render(good);assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw)
for value in [dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=1,output=raw.decode()),dict(exit_code=0,output='')]:fails(lambda value=value:exact_return(value,raw))
# Conservative independent string-size bound, not actual-source processing.
largest=copy.deepcopy(good);s=largest['projection']
for k,v in list(s.items()):
 if type(v)is int:s[k]=160000000000
s['matched_matrix_rowmajor_1_to_5']=[400000]*25;s['control_matrix_rowmajor_1_to_5']=[400000]*25;s['signed_difference_minus4_to4']=[400000]*9;s['per_writer_equal_total_matched_control']=[[99,400000,400000,400000,400000]for _ in range(40)]
upper=render(largest);checks['all_valid_aggregate_ASCII_bound_bytes']=len(upper);assert len(upper)<=4096
for role in ['A','B']:
 d=gp['inputs'][role];path=io.local(d['path']);original=path.read_bytes();path2=ROOT+'/bad_gzip_'+role+'.bin';io.local(path2).open('xb').write(original+b'TRAIL');descriptor=copy.deepcopy(d);descriptor['path']=path2;badp=copy.deepcopy(gp);badp['inputs'][role]=descriptor
 fails(lambda badp=badp:io.validate(badp,True))
checks['source_hash_refusals']=2
controls=io.BASE+'/source_free_controls.json';io.write(controls,dict(utc=io.now(),status='PASS',checks=checks,owned_only=True,actual_source_runs=0))
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1048*.py')]+[p.relative_to(R).as_posix()for p in io.local(ROOT).rglob('*')if p.is_file()]+[controls,io.REG,io.SPEC,'experiments/E1048_RECORDED_GROUP_REPEATABILITY_PROTOCOL.md'];io.write('data/metadata/E1048_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,bindings={p:io.sha(p)for p in sorted(set(paths))},actual_source_pairing_runs=0));print('E1048 owned metadata/pair/matrix/process/forgery/whole-return qualification PASS.')
