"""Full actor evidence audit, typed equality and unchanged physical limits."""
import json
from tools import E932_io as io
from tools.E932_reference import evaluate
def same(a,b):return json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(',',':'),allow_nan=False)
def assess(case,outputs):
 if len(outputs)!=2:raise ValueError('requires two outputs')
 a,b=outputs
 for v,role in zip(outputs,['A','B']):
  if v['role']!=role or v['implementation_SHA256']!=io.sha('tools/E932_'+('producer'if role=='A'else'reference')+'.py'):raise ValueError('role/implementation')
  if v['post_hook_implementation_loaded_directly_from_source']is not True or v['no_pixel_entropy_decode_or_view']is not True:raise ValueError('coverage flags')
  if v['post_hook_denials']:return dict(P0='NOT_READY_TECHNICAL_GATE',P1='POST_HOOK_DENIAL',prediction_pass=None,analysis=None)
 if a['status']!=b['status']or not same(a['entity'],b['entity'])or not same(a['result'],b['result'])or not same(a['metadata_hashes'],b['metadata_hashes']):return dict(P0='NOT_READY_TECHNICAL_GATE',P1='ACTOR_DISAGREEMENT',prediction_pass=None,analysis=None)
 if a['status']=='REFUSED':return dict(P0='PASS_SCOPED_PROVENANCE',P1='NOT_READY_CONTRACT',prediction_pass=None,analysis=None)
 if a['status']!='COMPLETE' or a['metadata_hashes']!=case['metadata_SHA256']:raise ValueError('status/metadata hashes')
 data={key:io.read(path)for key,path in case['metadata_paths'].items()}
 expected=evaluate(data,case,case['metadata_SHA256'],a['entity'])
 if not same(expected,a['result']):raise ValueError('reconstructed result')
 for v,role in zip(outputs,['A','B']):
  implementation='tools/E932_'+('producer'if role=='A'else'reference')+'.py'
  desired=[dict(path=implementation,phase='IMPLEMENTATION')]
  desired +=[dict(path=p,phase='METADATA')for p in case['metadata_paths'].values()]
  if a['entity']['available']:desired.append(dict(path=case['entity_path'],phase='ENCODED_ENTITY'))
  desired +=[dict(path=p,phase='METADATA_REHASH')for p in case['metadata_paths'].values()]
  if not same(v['admitted_project_reads'],desired):raise ValueError('post-hook complete read path')
 if any(expected[k]!=want for k,want in dict(physical_foliation='NOT_VERIFIED',leaf_boundary='NOT_VERIFIED',ink_truth='NOT_VERIFIED',layout_view='NOT_AUTHORIZED',H006='UNTESTED',unlocated_public_overlap='UNKNOWN').items()):raise ValueError('physical promotion')
 if type(expected['prediction_pass'])is not bool or any(type(x)is not bool for x in expected['checks'].values()):raise ValueError('predicate types')
 return dict(P0='PASS_SCOPED_PROVENANCE',P1='NOMINAL_SOURCE_AND_ENCODED_FRAME_CONSISTENT_ONLY'if expected['prediction_pass']else'NOT_READY_SOURCE_OR_METADATA',prediction_pass=expected['prediction_pass'],analysis=expected)
