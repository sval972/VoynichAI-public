from pathlib import Path
import sys,copy,itertools,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1046_io_v2 as io,E1046_data_v2 as data,E1046_partition_A as A,E1046_partition_B as B
from tools.E1046_owned_v2 import bind
from tools.E1046_driver_v2 import run
from tools.E1046_worker_v2 import run as worker
from tools.E1046_audit_v2 import check_group
from tools.E1046_lifecycle_v2 import runtime,render,exact_return

def refuses(call):
 try:call()
 except (AssertionError,ValueError,TypeError,KeyError):return True
 raise RuntimeError('owned invalid control accepted')

def main():
 root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False);checks=[];p=bind(root+'/analytic/input');records,summary=data.load(p,'A');parts={}
 for name in ['PLANE','PLANE_WRITER']:
  left=A.groups(records,name);right=B.groups(records,name);assert left==right
  for i,g in enumerate(left):check_group(g,name,i,records)
  assert A.statistics(left,summary)==B.statistics(right,summary);parts[name]=A.statistics(left,summary);labels=sorted({r['header'][0]for r in records});options=[None]+labels;best=0
  for choices in itertools.product(options,repeat=len(left)):
   correct=0
   for g,choice in zip(left,choices):correct+=sum(records[i]['header'][0]==choice for i in g['members'])
   best=max(best,correct)
  assert best==parts[name]['oracle_correct_ceiling']
 assert parts['PLANE']['oracle_correct_ceiling']==4 and parts['PLANE_WRITER']['oracle_correct_ceiling']==5 and summary['original_recorded_correct']==5 and summary['original_recorded_correct']>parts['PLANE']['oracle_correct_ceiling']and summary['unsupported']==1;checks.append('owned_finite_oracle_enumeration_and_writer_dependent_predictor_exceeds_plane_only_ceiling')
 tied=A.groups(records,'PLANE')[1];assert tied['max_labels']==[66,67];checks.append('all_tied_maxima_preserved')
 group=A.groups(records,'PLANE_WRITER')[0]
 mutations=[('duplicate',lambda g:g['members'].append(g['members'][0])),('drop',lambda g:g['members'].pop()),('key',lambda g:g.__setitem__('bits','ff'*32)),('label_count',lambda g:g['label_counts'][0].__setitem__(1,999)),('maxima',lambda g:g.__setitem__('max_labels',[])),('ordinal',lambda g:g.__setitem__('ordinal',99)),('size_bool',lambda g:g.__setitem__('size',True)),('prediction',lambda g:g.__setitem__('observed_prediction_values',[66])),('writer_key',lambda g:g.__setitem__('writer_label',65))]
 for name,change in mutations:
  bad=copy.deepcopy(group);change(bad);assert refuses(lambda:check_group(bad,'PLANE_WRITER',0,records));checks.append('parent_'+name+'_refusal')
 io.write(io.BASE+'/source_free_controls_v2.json',dict(utc=io.now(),status='PASS',analytic_argument='reports/E1046_SOURCE_FREE_CEILING_ARGUMENT.md',analytic_argument_SHA256=io.sha('reports/E1046_SOURCE_FREE_CEILING_ARGUMENT.md'),owned_plane_ceiling=4,owned_writer_ceiling=5,owned_writer_dependent_correct=5,unsupported_policy_loss=1,finite_oracle_enumeration_not_general_or_predictive_proof=True,actual_source_grouping_runs=0))
 p=bind(root+'/poison/input',cap=0);cp=root+'/poison/config.json';io.write(cp,dict(problem=p));calls=[]
 def poison(*args):calls.append(True);raise RuntimeError('grouping before full source and budget eligibility')
 saved=[A.groups,B.groups]
 try:
  A.groups=B.groups=poison
  for role in ['A','B']:
   path=root+'/poison/'+role+'.json';assert worker(role,cp,path,True)==0;v=io.read(path);assert v['status']=='CENSORED_LOGICAL_MEMBERSHIPS'and not v['partitions']and v['groups_evaluated']==0
 finally:A.groups,B.groups=saved
 assert not calls;checks.append('whole_source_overcap_zero_grouping_poison')
 for kind,primary,secondary in [('mixed',True,True),('cross_writer',True,False),('unambiguous',False,False),('unsupported',False,False),('empty',False,False)]:
  folder=root+'/pipeline_'+kind;p=bind(folder+'/input',kind);cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is primary and a['secondary_prediction_pass']is secondary and a['complete_partition_ledgers_identical']is True;raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
  for bad in [dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:assert refuses(lambda:exact_return(bad,raw))
  checks.append(kind+'_complete_pipeline_original_aggregate')
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','bad_member','ledger_missing','ledger_mutation','ledger_truncation','receipt_missing','receipt_mutation','receipt_truncation','input_mutation']:
   folder=root+'/'+role+'_'+fault;p=bind(folder+'/input');cp=folder+'/config.json';io.write(cp,dict(problem=p,faults={role:fault}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['secondary_prediction_pass']is None and a['P0']!='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 folder=root+'/both_bad_member';p=bind(folder+'/input');cp=folder+'/config.json';io.write(cp,dict(problem=p,faults={role:'bad_member'for role in ['A','B']}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']!='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None;checks.append('parent_rejects_identical_both_actor_invalid_membership')
 transforms=[('header_bool',lambda fs,ps:fs[0]['header'].__setitem__(0,True)),('ordinal',lambda fs,ps:fs[0].__setitem__('ordinal',99)),('bits_length',lambda fs,ps:fs[0].__setitem__('bits','ff'*31)),('domain',lambda fs,ps:fs[0].__setitem__('bits',None)),('prediction_bool',lambda fs,ps:ps[0].__setitem__('recorded_prediction',True)),('wrong_correct_flag',lambda fs,ps:ps[0].__setitem__('recorded_correct',False)),('duplicate_header',lambda fs,ps:fs[1].__setitem__('header',copy.deepcopy(fs[0]['header'])))]
 for name,transform in transforms:
  folder=root+'/source_'+name;p=bind(folder+'/input',transform=transform);cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['secondary_prediction_pass']is None and a['all_owned_children_ended'];checks.append('source_'+name+'_refusal')
 def inconsistent(fs,ps):ps[1]['recorded_prediction']=66;ps[1]['recorded_correct']=True
 folder=root+'/constancy';p=bind(folder+'/input',transform=inconsistent);cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['secondary_prediction_pass']is None;checks.append('inconsistent_writer_conditioned_saved_predictions_NOT_READY_not_rewritten')
 for name in ['truncated','trailing','second_member']:
  folder=root+'/source_'+name;p=bind(folder+'/input')
  for role in ['A','B']:
   d=p['inputs'][role]['features'];raw=io.local(d['path']).read_bytes();body=raw[:-8]if name=='truncated'else raw+b'X'if name=='trailing'else raw+raw;path=folder+'/'+role+'_broken.gz';io.local(path).open('xb').write(body);receipt=io.read(d['receipt']);receipt.update(compressed_bytes=len(body),compressed_SHA256=io.sha(path));rp=folder+'/'+role+'_broken_receipt.json';io.write(rp,receipt);d.update(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp))
  cp=folder+'/config.json';io.write(cp,dict(problem=p));calls=[];saved=[A.groups,B.groups]
  try:
   A.groups=B.groups=poison
   for role in ['A','B']:
    path=folder+'/'+role+'.json';assert worker(role,cp,path,True)==0;v=io.read(path);assert v['status']=='CONTRACT_REFUSAL'and v['groups_evaluated']==0 and v['projection']is None
  finally:A.groups,B.groups=saved
  assert not calls;checks.append(name+'_EOF_refusal_before_any_grouping')
 p=bind(root+'/strict/input');bad=copy.deepcopy(p);bad['logical_membership_cap']=True;assert refuses(lambda:io.validate(bad,True));bad=copy.deepcopy(p);bad['partitions']=['ANSWER','PLANE_WRITER'];assert refuses(lambda:io.validate(bad,True));checks.append('strict_budget_and_no_answer_leakage_key_variant')
 fixture=io.read(root+'/pipeline_mixed/audit.json');huge=copy.deepcopy(fixture);huge['projection']['OWNED_padding']='x'*5000;assert refuses(lambda:render(huge));checks.append('whole_aggregate_cap_no_shortening')
 assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/launch_permit.json').exists();r=runtime();assert len(r)>=3 and len({d['path']for d in r})==len(r)
 for p in (R/'tools').glob('*E1046*.py'):ast.parse(p.read_text())
 paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1046*.py')]+['tools/E1039_container.py','tools/E1039_writer.py','tools/E1039_io.py','tools/E1045_io.py','tools/E1010_process_tree_v2.py','reports/E1046_SOURCE_FREE_CEILING_ARGUMENT.md',io.BASE+'/source_free_controls_v2.json'];io.write('data/metadata/E1046_qualification_v2.json',dict(utc=io.now(),status='PASS',checks=checks,actual_source_grouping_runs=0,owned_predictions_general_writer_conditioned_not_recomputed_E1045=True,runtime_files=r,bindings={p:io.sha(p)for p in paths}));print('E1046 owned complete partitions/maxima/oracle enumeration/writer-conditioned counterexample/membership/source/EOF/process/original-return qualification PASS; no actual grouping.')
if __name__=='__main__':main()
