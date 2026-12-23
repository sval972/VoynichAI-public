from tools.E896_common import local,sha
def pins(s):
 keys={'version','inputs','expected','primary_edge_cohort','interior_cohort','bounds','input_byte_cap','decoded_gzip_cap','JSONL_line_cap','record_cap','ledger_cap','projection_scalar_cap','fresh_reused_native_TRAIN_body_and_shape_analysis','no_validation_final_or_image_input'}
 if type(s)is not dict or set(s)!=keys or s['version']!='E995_LAST_ELIGIBLE_NATIVE_V1':raise ValueError('source spec')
 fixed={'input_byte_cap':8*2**20,'decoded_gzip_cap':128*2**20,'JSONL_line_cap':2**20,'record_cap':100000,'ledger_cap':96*2**20,'projection_scalar_cap':4096}
 if any(type(s[k])is not int or s[k]!=v for k,v in fixed.items())or type(s['bounds'])is not list or any(type(v)is not int for v in s['bounds'])or s['bounds']!=[1,2,4]or s['fresh_reused_native_TRAIN_body_and_shape_analysis']is not True or s['no_validation_final_or_image_input']is not True:raise ValueError('fixed caps and roles')
 if s['primary_edge_cohort']!='CONSERVATIVE_P0P1_EDGE_SENSITIVITY'or s['interior_cohort']!='CONSERVATIVE_P0P1_LOCAL':raise ValueError('cohorts')
 ex=s['expected'];names={'targets','cells','questions','resource_rows','vocabularies','distinct_old_shapes'}
 if type(ex)is not dict or set(ex)!=names or any(type(ex[k])is not int or not 1<=ex[k]<=100000 for k in names-{'vocabularies'})or type(ex['vocabularies'])is not list or not ex['vocabularies']or any(type(v)is not str or not v for v in ex['vocabularies'])or ex['vocabularies']!=sorted(set(ex['vocabularies'])):raise ValueError('expected frame')
 inputs=s['inputs'];wanted={'questions','cells','targets','resources','old_neighbor_cache','old_question_outcomes','split_metadata'}
 if type(inputs)is not dict or set(inputs)!=wanted:raise ValueError('input slots')
 paths={}
 for d in inputs.values():
  if type(d)is not dict or set(d)!={'path','bytes','sha256'}or type(d['path'])is not str or type(d['bytes'])is not int or not 0<=d['bytes']<=s['input_byte_cap']or type(d['sha256'])is not str or len(d['sha256'])!=64 or any(c not in '0123456789abcdef'for c in d['sha256']):raise ValueError('descriptor')
  p=local(d['path'])
  if d['path']in paths or p.stat().st_size!=d['bytes']or sha(d['path'])!=d['sha256']:raise ValueError('input identity')
  paths[d['path']]=d['sha256']
 return paths
def unchanged(before):
 for path,h in before.items():
  if sha(path)!=h:raise ValueError('source changed')
