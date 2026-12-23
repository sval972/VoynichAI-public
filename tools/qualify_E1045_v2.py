from pathlib import Path
import sys,itertools,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1045_io as io,E1045_geometry_A as A,E1045_geometry_B as B,E1045_data as data
from tools.E1045_owned import bind,fixtures,row
from tools.E1045_driver import run
from tools.E1045_worker import run as worker
from tools.E1045_lifecycle import runtime,render,exact_return
from tools.E1042_construct import construct
from tools.E1042_geometry_A import incidence
from tools.E1039_writer import Writer
from tools.E1039_container import rows

def refuses(call):
 try:call()
 except (AssertionError,ValueError,TypeError,KeyError):return True
 raise RuntimeError('owned invalid control accepted')

def main():
 root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False);checks=[];digest=hashlib.sha256();points=list(itertools.product(range(-1,2),repeat=2));count=0
 for p,q,r in itertools.product(points,repeat=3):
  groups=[[p,q],[r]];left=A.feature(groups);assert left==B.feature(groups)and A.describe(groups)==B.describe(groups);digest.update(io.canonical(dict(ordinal=count,groups=groups,bits=left)));count+=1
  witness=incidence(groups)['first_witness']
  if witness is not None:
   c=construct(groups,witness);changed=[[tuple(v)for v in g]for g in c['generated_groups']];assert A.feature(changed)==B.feature(changed)==left
 assert count==729;checks.append('729_exhaustive_owned_triples_exact_planes_and_generated_union_invariance')
 horizontal=[[(0,0),(2,0)]];vertical=[[(0,0),(0,2)]];diagonal=[[(0,0),(2,2)]];separate=[[(0,0)],[(2,0)]]
 expected_horizontal=sum(1<<(16*y+x)for y in [7,8]for x in range(16));expected_vertical=sum(1<<(16*y+x)for y in range(16)for x in [7,8]);diagonal_cells={(i,i)for i in range(16)}|{(i,i+1)for i in range(15)}|{(i+1,i)for i in range(15)};expected_diagonal=sum(1<<(16*y+x)for x,y in diagonal_cells);expected_separate=sum(1<<(16*y+x)for y in [7,8]for x in [0,15])
 for groups,expected in [(horizontal,expected_horizontal),(vertical,expected_vertical),(diagonal,expected_diagonal),(separate,expected_separate)]:assert A.feature(groups)==B.feature(groups)==expected.to_bytes(32,'little').hex()
 assert A.feature(horizontal)!=A.feature(separate)and len(diagonal_cells)==46;assert A.feature([[(1,1)],[(1,1)]])is None and B.feature([[(1,1)],[(1,1)]])is None;checks.append('hand_planes_boundary_touches_flat_axes_singletons_no_cross_group_bridge_and_zero_extent')
 extra=[ [[(-2147483648,0),(2147483647,0)],[(0,0)]], [[(0,0),(1,0),(1,0),(2,0)]], [[(0,0),(1,0)],[(1,0),(2,0)]] ]
 for groups in extra:
  base=A.feature(groups);assert base==B.feature(groups)
  changed=[[(3*x+11,3*y-7)for x,y in g]for g in groups];assert A.feature(changed)==B.feature(changed)==base
  reversed_groups=[list(reversed(g))for g in reversed(groups)];assert A.feature(reversed_groups)==B.feature(reversed_groups)==base
 checks.append('int32_extremes_duplicates_regrouping_positive_isotropic_translation_and_order_invariance')
 for n in range(65536):assert A.distance(0,n)==B.distance(0,n)==sum((n>>k)&1 for k in range(16))
 for n in [0,1,1<<255,(1<<256)-1,int('aa'*32,16),int('55'*32,16)]:assert A.distance(n,0)==B.distance(n,0)and A.distance(n,n)==B.distance(n,n)==0
 assert A.distance(0,(1<<256)-1)==B.distance(0,(1<<256)-1)==256;checks.append('65536_exhaustive_hamming_and_full256bit_extremes')
 def f(i,bits,label,writer):return dict(ordinal=i,bits=None if bits is None else bits.to_bytes(32,'little').hex(),_integer=bits,header=[label,'UJI',writer,1])
 cycle={65:66,66:65};control=[f(0,0,65,1),f(1,0,66,1),f(2,1,65,2),f(3,1,65,3)];left=A.prediction(0,control,cycle);assert left==B.prediction(0,control,cycle)and left['recorded_prediction']==65 and left['wrong_prediction']==66 and left['minimum_distance']==1 and left['minimum_mask_hex']=='0c';control[3]['header'][0]=66;assert A.prediction(0,control,cycle)==B.prediction(0,control,cycle)and A.prediction(0,control,cycle)['abstention_reason']=='MIXED_MINIMUM_LABELS'
 assert A.prediction(0,control[:2],cycle)==B.prediction(0,control[:2],cycle)and A.prediction(0,control[:2],cycle)['abstention_reason']=='NO_ELIGIBLE_CANDIDATE';control[0]['bits']=None;control[0]['_integer']=None;assert A.prediction(0,control,cycle)==B.prediction(0,control,cycle)and A.prediction(0,control,cycle)['abstention_reason']=='UNSUPPORTED_ZERO_EXTENT';many=[f(i,0,65,1 if i==0 else 2)for i in range(300)];assert A.prediction(0,many,cycle)==B.prediction(0,many,cycle)and int.from_bytes(bytes.fromhex(A.prediction(0,many,cycle)['minimum_mask_hex']),'little')==(1<<300)-2;checks.append('complete_ties_mixed_labels_writer_exclusion_unsupported_no_candidates_wrong_cycle_and_long_bitset')
 io.write(io.BASE+'/source_free_controls.json',dict(utc=io.now(),status='PASS',exhaustive_geometric_cases=count,exhaustive_hamming_cases=65536,complete_geometry_fingerprint=digest.hexdigest(),argument='reports/E1045_SOURCE_FREE_FEATURE_ARGUMENT.md',argument_SHA256=io.sha('reports/E1045_SOURCE_FREE_FEATURE_ARGUMENT.md'),actual_source_features_or_predictions=0,finite_controls_not_physical_or_universal_evidence=True))
 for cap in ['cell','distance']:
  folder=root+'/poison_'+cap;p=bind(folder+'/input',**{cap+'_cap':0});cp=folder+'/config.json';io.write(cp,dict(problem=p));calls=[]
  def poison(groups):calls.append(True);raise RuntimeError('feature before completed whole-cohort budget gate')
  saved=[A.feature,B.feature]
  try:
   A.feature=B.feature=poison
   for role in ['A','B']:
    dest=folder+'/'+role+'.json';assert worker(role,cp,dest,True)==0;v=io.read(dest);assert v['status']=='CENSORED_LOGICAL_BUDGET'and v['feature_records_evaluated']==v['prediction_records_evaluated']==0 and set(v['ledgers'])=={'preflight'}
  finally:A.feature,B.feature=saved
  assert calls==[];checks.append(cap+'_overcap_full_preflight_zero_feature_poison')
 for kind,primary,secondary in [('positive',True,True),('ambiguous',False,True),('same_writer',False,True),('unsupported',False,None)]:
  folder=root+'/pipeline_'+kind;p=bind(folder+'/input',kind);cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is primary and a['secondary_prediction_pass']is secondary and a['all_owned_children_ended'];raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
  if kind=='positive':assert a['projection']['predictions']['queries']==8 and a['projection']['predictions']['recorded_correct']==8 and a['projection']['predictions']['wrong_correct']==0
  if kind=='unsupported':assert a['projection']['predictions']['queries']==8 and a['projection']['predictions']['recorded_abstained']==8 and a['projection']['predictions']['unsupported_queries']==8
  for bad in [dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:assert refuses(lambda:exact_return(bad,raw))
  checks.append(kind+'_complete_pipeline_original_aggregate')
 for role in ['A','B']:
  faults=['failure','missing','deadline','disagreement','input_mutation','control_mutation','minimum_self']
  for phase in ['preflight','features','predictions']:
   for tail in ['ledger_missing','ledger_mutation','ledger_truncation','receipt_missing','receipt_mutation','receipt_truncation']:faults.append(phase+'_'+tail)
  for fault in faults:
   folder=root+'/'+role+'_'+fault;p=bind(folder+'/input');cp=folder+'/config.json';io.write(cp,dict(problem=p,faults={role:fault}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['secondary_prediction_pass']is None and a['P0']!='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 folder=root+'/both_minimum_self';p=bind(folder+'/input');cp=folder+'/config.json';io.write(cp,dict(problem=p,faults={role:'minimum_self'for role in ['A','B']}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['P0']!='PASS_SCOPED_PROVENANCE';checks.append('parent_rejects_identical_both_actor_ineligible_self_minima')
 for name,mutator in [('coordinate_bool',lambda r:r['strokes'][0]['points'][0].__setitem__(0,True)),('bad_ordinal',lambda r:r.__setitem__('ordinal',99)),('empty_group',lambda r:r['strokes'][0].update(point_count=0,points=[])),('bad_writer',lambda r:r['header'].__setitem__('writer_number',999)),('bad_codepoint',lambda r:r['header'].__setitem__('codepoint',True))]:
  folder=root+'/'+name;p=bind(folder+'/input');source=fixtures();data_rows=[row(i,h,g)for i,(h,g)in enumerate(source)];mutator(data_rows[0])
  for role in ['A','B']:
   path=folder+'/'+role+'_invalid.gz';w=Writer(path,p['container_limits'])
   for r in data_rows:w.add(r)
   receipt=w.receipt();rp=folder+'/'+role+'_invalid_receipt.json';io.write(rp,receipt);p['inputs'][role]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp),rows=len(data_rows),decoded_SHA256=receipt['decoded_SHA256'])
  cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['secondary_prediction_pass']is None and a['all_owned_children_ended'];checks.append(name+'_full_source_contract_refusal')
 folder=root+'/strict';p=bind(folder+'/input');bad=copy.deepcopy(p);bad['logical_cell_cap']=True;assert refuses(lambda:io.validate(bad,True));bad=copy.deepcopy(p);bad['grid_side']=32;assert refuses(lambda:io.validate(bad,True));checks.append('strict_integer_caps_fixed_grid_no_variants')
 # The inherited container is unchanged; exercise its cap/EOF/trailing gates directly.
 d=p['inputs']['A'];receipt=io.read(d['receipt']);base_limits=p['container_limits']
 for key,value in [('record_cap',0),('record_logical_cap',1),('ledger_logical_cap',1),('ledger_compressed_cap',1)]:
  limits=dict(base_limits,**{key:value});assert refuses(lambda:list(rows(d['path'],receipt,limits)))
 raw=io.local(d['path']).read_bytes()
 for name,body in [('trailing',raw+b'X'),('second_member',raw+raw),('truncated',raw[:-8])]:
  path=folder+'/'+name+'.gz';io.local(path).open('xb').write(body);r=dict(receipt,compressed_bytes=len(body),compressed_SHA256=io.sha(path));assert refuses(lambda:list(rows(path,r,base_limits)))
 checks.append('strict_container_caps_EOF_trailing_and_second_member')
 assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/launch_permit.json').exists();r=runtime();assert len(r)>=3 and len({d['path']for d in r})==len(r);paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1045*.py')]+['tools/E1039_container.py','tools/E1039_writer.py','tools/E1039_parser_A.py','tools/E1039_parser_B.py','tools/E1040_data.py','tools/E1040_io.py','tools/E1040_geometry_A.py','tools/E1042_construct.py','tools/E1042_geometry_A.py','tools/E1010_process_tree_v2.py','data/metadata/E1039_input_spec.json','reports/E1045_SOURCE_FREE_FEATURE_ARGUMENT.md',io.BASE+'/source_free_controls.json'];io.write('data/metadata/E1045_qualification_v2.json',dict(utc=io.now(),status='PASS',checks=checks,actual_source_features_or_predictions=0,runtime_files=r,bindings={p:io.sha(p)for p in paths}));print('E1045 owned exact geometry/feature invariance/Hamming/complete ties/denominator/wrong labels/budget/containers/process/full original return qualification PASS; no actual source features or scoring.')
if __name__=='__main__':main()
