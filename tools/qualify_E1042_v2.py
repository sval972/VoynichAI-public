from pathlib import Path
import sys,itertools,hashlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1042_io as io
from tools import E1042_geometry_A as A,E1042_geometry_B as B
from tools.E1042_owned import bind,FIXTURES,row
from tools.E1042_driver import run
from tools.E1042_worker import run as worker
from tools.E1042_construct import construct,verify_certificate,serialize,grammar
from tools.E1042_union_B import verify as verify_union,equal,covers
from tools.E1042_lifecycle import runtime,render,exact_return
from tools.E1039_writer import Writer

def refuses(call):
 try:call()
 except (AssertionError,ValueError,TypeError):return True
 raise RuntimeError('owned invalid control accepted')

def main():
 root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False);checks=[];points=list(itertools.product(range(-1,2),repeat=2));digest=hashlib.sha256();cases=positive=0;parameters=io.read('data/metadata/E1039_input_spec.json');header=row(0,[[(0,0)]])['header']
 for q,a,b in itertools.product(points,repeat=3):
  hit=A.on(q,a,b);assert type(hit)is bool and hit==B.on(q,a,b);groups=[[q],[a,b]];left=A.incidence(groups);right=B.incidence(groups);assert left==right and A.describe(groups)==B.describe(groups);digest.update(io.canonical(dict(ordinal=cases,q=q,a=a,b=b,hit=hit,incidence=left)));cases+=1
  if left['first_witness']is not None:
   c=construct(groups,left['first_witness']);assert verify_certificate(groups,c)and verify_union(groups,c);raw=serialize(header,c['generated_groups']);assert grammar(raw,header,c['generated_groups'],parameters);positive+=1
 assert cases==729 and positive>0;checks.append('729_exhaustive_point_segment_and_complete_ordered_selectors_with_all_positive_constructions')
 extra=[ [[(1,0)],[(0,0),(3,0)]], [[(0,0)],[(0,0)]], [[(0,0),(0,0)],[(0,0),(0,0),(1,1)]], [[(-2147483648,0),(2147483647,0)],[(0,0),(-2147483648,0)]], [[(0,0),(2,0),(1,0)],[(4,0),(3,0),(1,0)],[(-2,0),(0,0)]] ]
 for groups in extra:
  left=A.incidence(groups);assert left==B.incidence(groups)and A.describe(groups)==B.describe(groups);c=construct(groups,left['first_witness']);assert verify_certificate(groups,c)and verify_union(groups,c)and grammar(serialize(header,c['generated_groups']),header,c['generated_groups'],parameters)
 groups=extra[0];c=construct(groups,A.incidence(groups)['first_witness']);assert any(t['t0'][1]==3 or t['t1'][1]==3 for t in c['edge_certificate']);checks.append('integer_coordinates_with_rational_parameters_singletons_duplicates_collinear_and_int32_extremes')
 no_sample_cross=[[(0,0),(1,1)],[(0,1),(1,0)]];assert A.incidence(no_sample_cross)==B.incidence(no_sample_cross)and A.incidence(no_sample_cross)['first_witness']is None;checks.append('nonrecorded_crossing_not_selected')
 bad=copy.deepcopy(c);moving=next(k for k,(u,v)in enumerate(zip(c['merged_points'],c['merged_points'][1:]))if u!=v);t=bad['edge_certificate'][moving];t['t0']=[0,1]if t['t0']!=[0,1]else[1,1];assert refuses(lambda:verify_certificate(groups,bad))and verify_union(groups,bad);checks.append('certificate_corruption_detected_without_direct_verifier_using_certificate')
 for name,change in [('missing_certificate',lambda v:v['edge_certificate'].pop()),('noninteger_point',lambda v:v['merged_points'][0].__setitem__(0,.5)),('out_of_range',lambda v:v['merged_points'][0].__setitem__(0,2147483648)),('wrong_group_count',lambda v:v['generated_groups'].append([[0,0]]))]:
  bad=copy.deepcopy(c);change(bad);assert refuses(lambda:verify_certificate(groups,bad));checks.append(name+'_rejected')
 original=[((0,0),(4,0))];gap=[((0,0),(1,0)),((2,0),(4,0))];bridge=[((0,0),(4,0)),((0,0),(0,1))];assert not equal(original,gap)and not equal(original,bridge)and not covers(((0,0),(4,0)),[((0,-1),(4,1))])and not covers(((3,0),(3,0)),[((0,0),(2,0))])and covers(((1,0),(1,0)),original);checks.append('direct_union_positive_gap_extra_bridge_noncollinear_and_degenerate_negative_controls')
 raw=serialize(header,c['generated_groups'])
 for bad in [raw.replace(b'NUMSTROKES 1',b'NUMSTROKES 2'),raw.replace(b'trn_',b'tst_'),raw.replace(b'POINTS',b'POINTX'),raw[:-2],raw.replace(b'WORD A',b'WORD AA')]:assert refuses(lambda:grammar(bad,header,c['generated_groups'],parameters))
 checks.append('generated_header_group_count_grammar_and_truncation_refusals')
 io.write(io.BASE+'/source_free_controls.json',dict(utc=io.now(),status='PASS',exhaustive_point_segment_cases=cases,positive_constructed_controls=positive,complete_comparison_fingerprint=digest.hexdigest(),analytic_argument='reports/E1042_SOURCE_FREE_GROUPING_ARGUMENT.md',analytic_argument_SHA256=io.sha('reports/E1042_SOURCE_FREE_GROUPING_ARGUMENT.md'),finite_checks_not_general_or_physical_proof=True,actual_source_geometry_runs=0))
 folder=root+'/censored_poison';p=bind(folder+'/input',cap=0);cp=folder+'/config.json';io.write(cp,dict(problem=p));calls=[]
 def poison(groups):calls.append(True);raise RuntimeError('incidence forbidden before whole-cohort eligibility')
 saved=[A.incidence,B.incidence]
 try:
  A.incidence=B.incidence=poison
  for role in ['A','B']:
   dest=folder+'/'+role+'.json';assert worker(role,cp,dest,True)==0;v=io.read(dest);assert v['status']=='CENSORED_LOGICAL_PAIR_BUDGET'and v['graphs']is None and v['geometry_records_evaluated']==0 and v['construction']is None and v['projection']['incidence']is None
 finally:A.incidence,B.incidence=saved
 assert calls==[];checks.append('overcap_complete_preflight_zero_incidence_poison')
 large=[[(k,0)for k in range(514)],[(0,0)]]
 variants=[('positive',None,None,True,True),('absent',[no_sample_cross],None,False,None),('singleton',[[[(0,0)],[(0,0)]]],None,True,True),('selected_censored',[large,extra[0]],None,True,None),('censored',None,0,None,None),('empty',[],None,False,None)]
 for name,fixtures,cap,primary,secondary in variants:
  folder=root+'/pipeline_'+name;p=bind(folder+'/input',fixtures,cap);cp=folder+'/config.json';io.write(cp,dict(problem=p));audit=run(cp,folder+'/run',True);io.write(folder+'/audit.json',audit);assert audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['prediction_pass']is primary and audit['secondary_prediction_pass']is secondary and audit['all_owned_children_ended'];raw=render(audit);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
  if name=='positive':assert audit['projection']['incidence']==dict(records=4,multi_group_records=3,incident_records=1,positive_ordered_pairs=4)
  if name=='selected_censored':assert audit['projection']['construction']['status']=='CENSORED_SELECTED_SEGMENT_CAP'
  for bad in [dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:assert refuses(lambda:exact_return(bad,raw))
  checks.append(name+'_full_pipeline_original_return')
 for role in ['A','B']:
  faults=['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','receipt_missing','receipt_mutation','receipt_truncation','input_mutation','preflight_ledger_missing','preflight_ledger_mutation','preflight_ledger_truncation','preflight_receipt_missing','preflight_receipt_mutation','preflight_receipt_truncation','construction_missing','construction_mutation','control_mutation']
  for fault in faults:
   folder=root+'/'+role+'_'+fault;p=bind(folder+'/input');cp=folder+'/config.json';io.write(cp,dict(problem=p,faults={role:fault}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['secondary_prediction_pass']is None and a['P0']!='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 for name,mutator in [('coordinate_bool',lambda r:r['strokes'][0]['points'][0].__setitem__(0,True)),('bad_ordinal',lambda r:r.__setitem__('ordinal',99)),('empty_group',lambda r:r['strokes'][0].update(point_count=0,points=[])),('coordinate_out_of_range',lambda r:r['strokes'][0]['points'][0].__setitem__(0,2147483648))]:
  folder=root+'/'+name;p=bind(folder+'/input',fixtures=FIXTURES[:1]);bad=row(0,FIXTURES[0]);mutator(bad)
  for role in ['A','B']:
   path=folder+'/'+role+'_invalid.gz';writer=Writer(path,p['container_limits']);writer.add(bad);r=writer.receipt();rp=folder+'/'+role+'_invalid_receipt.json';io.write(rp,r);p['inputs'][role]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp),rows=1,decoded_SHA256=r['decoded_SHA256'])
  cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['secondary_prediction_pass']is None and a['all_owned_children_ended'];checks.append(name+'_source_contract_refusal')
 p=bind(root+'/strict/input');p['logical_pair_cap']=True;assert refuses(lambda:io.validate(p,True));checks.append('strict_budget_integer')
 assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/launch_permit.json').exists();r=runtime();assert len(r)>=3 and len({d['path']for d in r})==len(r);paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1042*.py')]+['tools/E1039_container.py','tools/E1039_writer.py','tools/E1039_parser_A.py','tools/E1039_parser_B.py','tools/E1010_process_tree_v2.py','data/metadata/E1039_input_spec.json','reports/E1042_SOURCE_FREE_GROUPING_ARGUMENT.md',io.BASE+'/source_free_controls.json'];io.write('data/metadata/E1042_qualification_v2.json',dict(utc=io.now(),status='PASS',checks=checks,actual_source_geometry_runs=0,runtime_files=r,bindings={p:io.sha(p)for p in paths}));print('E1042 owned exact selectors/constructions/independent union and grammar/budget/ledger/receipt/source/process/original-return qualification PASS; no actual source geometry.')
if __name__=='__main__':main()
