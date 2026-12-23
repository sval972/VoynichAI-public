import copy,json,gzip,hashlib
from tools import E996_io as io
from tools.E660_independent_powers import power
from src.statistics.carry_copy_shapes import shape_parameters,shape_signature,accepts_shape
from tools.E991_ledger_io import canonical
def encode(rows):return b''.join(canonical(row)for row in rows)
def problem(folder,kind='positive'):
 io.local(folder).mkdir(parents=True,exist_ok=False);targets=[];split={};questions=[];cells=[];cache=[];by_signature={};old=[];vocab='OWNED_RESOURCE'
 for cohort in ['CONSERVATIVE_P0P1_EDGE_SENSITIVITY','CONSERVATIVE_P0P1_LOCAL']:
  for witness in ['OWNED_A','OWNED_B']:
   for representation in ['EVA_CODEPOINT','STA_FORMAL']:
    i=len(targets);folio='owned_folio_'+str(i);split[folio]=dict(split='train');target=dict(parent_E671_row=i,E670_type_index=100+i,word='ababab',cohort=cohort,source_id=witness,representation=representation,power=power('ababab'),occurrences=1,references=[dict(folio_group=folio,owned=True)]);targets.append(target)
    for operator in [None,'a','b']:
     for L in [1,2,4]:
      qi=len(questions);ci=len(cells);p=shape_parameters(['a','b'],3,operator,L);questions.append(dict(question_id=qi,cell_id=ci,target=copy.deepcopy(target),vocabulary_view=vocab,parameters=p));cells.append(dict(cell_id=ci,cohort=cohort,source_id=witness,representation=representation,operator=operator,vocabulary_view=vocab,L=L,question_ids=[qi]))
 words=['CBABBABBA']if kind in ['negative','censored']else['ABABAB']if kind=='baseline'else['ABC','CBABBABBA','ABABAB']if kind=='mixed'else['ABC'];resources=[dict(vocabulary_view=vocab,word=word,power=power(word))for word in words]
 for row in questions:
  p=row['parameters'];sig=(vocab,)+shape_signature(p)
  if sig not in by_signature:
   neighbors=[i for i,r in enumerate(resources)if accepts_shape(r['word'],p)];cid=len(cache);by_signature[sig]=cid;cache.append(dict(cache_id=cid,signature=list(sig),representative_question=row['question_id'],neighbor_source_row_ids=neighbors,non_power_neighbor_source_row_ids=[i for i in neighbors if resources[i]['power']['maximal_exponent']%p['exponent']!=0]))
  value=cache[by_signature[sig]];old.append(dict(question_id=row['question_id'],cell_id=row['cell_id'],cache_id=value['cache_id'],neighbor_count=len(value['neighbor_source_row_ids']),non_power_neighbor_count=len(value['non_power_neighbor_source_row_ids']),status='WEAK_SHAPE_SUPPORTED'if value['neighbor_source_row_ids']else'NO_SHAPE_NEIGHBOR'))
 packets={'questions':questions,'cells':cells,'targets':targets,'resources':resources,'old_neighbor_cache':cache,'old_question_outcomes':old,'split_metadata':split};inputs={}
 for key,rows in packets.items():
  if key in ['questions','resources']:name=key+'.jsonl.gz';raw=gzip.compress(encode(rows),mtime=0)
  elif key in ['old_neighbor_cache','old_question_outcomes']:name=key+'.jsonl';raw=encode(rows)
  else:name=key+'.json';raw=(json.dumps(rows,ensure_ascii=True,sort_keys=True)+'\n').encode()
  path=folder+'/'+name;io.local(path).open('xb').write(raw);inputs[key]=dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
 spec=dict(version='E995_LAST_ELIGIBLE_NATIVE_V1',inputs=inputs,expected=dict(targets=len(targets),cells=len(cells),questions=len(questions),resource_rows=len(resources),vocabularies=[vocab],distinct_old_shapes=len(cache)),primary_edge_cohort='CONSERVATIVE_P0P1_EDGE_SENSITIVITY',interior_cohort='CONSERVATIVE_P0P1_LOCAL',bounds=[1,2,4],input_byte_cap=8*2**20,decoded_gzip_cap=128*2**20,JSONL_line_cap=2**20,record_cap=100000,ledger_cap=96*2**20,projection_scalar_cap=4096,fresh_reused_native_TRAIN_body_and_shape_analysis=True,no_validation_final_or_image_input=True)
 if kind=='refusal':spec['inputs']['questions']['sha256']='0'*64
 if kind=='nonpass':spec['version']='WRONG_OWNED_VERSION'
 return spec
def rewrite(s,key,value,raw=False):
 descriptor=s['inputs'][key]
 if raw:body=value
 elif key in ['questions','resources']:body=gzip.compress(encode(value),mtime=0)
 elif key in ['old_neighbor_cache','old_question_outcomes']:body=encode(value)
 else:body=(json.dumps(value,ensure_ascii=True,sort_keys=True)+'\n').encode()
 io.local(descriptor['path']).write_bytes(body);descriptor.update(bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
def owned_values(s):
 result={}
 for key,d in s['inputs'].items():
  raw=io.local(d['path']).read_bytes()
  if key in ['questions','resources']:result[key]=[json.loads(v)for v in gzip.decompress(raw).splitlines()]
  elif key in ['old_neighbor_cache','old_question_outcomes']:result[key]=[json.loads(v)for v in raw.splitlines()]
  else:result[key]=json.loads(raw)
 return result
def inputs(folder,kind='positive'):
 s=problem(folder,kind);source=folder+'/source.json';config=folder+'/config.json';out=folder+'/run';dest=folder+'/final.json';io.write(source,s);io.write(config,dict(version='E996_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return config,source,out,dest
def fresh(config,stem,good=True,fault=''):
 command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E996.py','--owned',config]+([fault]if fault else[]);t=io.owned(command,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)==good;return t
