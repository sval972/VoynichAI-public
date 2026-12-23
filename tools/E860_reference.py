import zlib,json,hashlib,re
from tools.E844_io import scalar
from tools.E858_reference import archive

def serial(v):return json.dumps(v,separators=(',',':'),allow_nan=False,sort_keys=True,ensure_ascii=True).encode('ascii')
def hashed(v):return hashlib.sha256(serial(v)).hexdigest()
def pairs_hook(rows):
 out={}
 for key,value in rows:
  if key in out:raise ValueError('duplicate JSON key')
  out[key]=value
 return out

def expand(raw):
 if len(raw)>2**21:raise ValueError('compressed limit')
 decoder=zlib.decompressobj(16+zlib.MAX_WBITS);plain=decoder.decompress(raw,2**23+1)
 if len(plain)>2**23 or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:raise ValueError('one complete bounded gzip member')
 return plain

def table(plain,consumed=48894):
 if len(plain)>2**23:raise ValueError('text bytes limit')
 text=scalar(plain.decode('utf-8'));rows=re.split('\n',text)
 if len(rows)>300000 or len(rows)<1+consumed or max(map(len,rows),default=0)>1024:raise ValueError('text row bounds')
 pairs=[];seen=set()
 for row in rows[1:1+consumed]:
  pieces=re.findall(r'\S+',row)
  if len(pieces)!=2 or tuple(pieces)in seen:raise ValueError('merge definition')
  pairs.append(pieces);seen.add(tuple(pieces))
 direct=[b for b in range(256) if 33<=b<=126 or 161<=b<=172 or 174<=b<=255];missing=[b for b in range(256) if b not in direct];mapping={b:chr(b) for b in direct}
 for index,b in enumerate(missing):mapping[b]=chr(256+index)
 values=[mapping[b] for b in direct+missing];vocab=values+[v+'</w>' for v in values]+[a+b for a,b in pairs]+['<start_of_text>','<end_of_text>']
 if len(vocab)!=514+consumed or len(set(vocab))!=514+consumed:raise ValueError('colliding vocabulary')
 return dict(header=rows[0],plain_bytes=len(plain),plain_SHA256=hashlib.sha256(plain).hexdigest(),LF_split_rows=len(rows),postheader_rows=len(rows)-1,consumed_merge_rows=consumed,unconsumed_postheader_rows=len(rows)-1-consumed,vocabulary_slots=len(vocab),unique_vocabulary_strings=len(set(vocab)),consumed_pairs_SHA256=hashed(pairs),vocabulary_slots_SHA256=hashed(vocab),seed_mapping_SHA256=hashed([[b,mapping[b]] for b in range(256)]),merge_words_not_displayed=True)

def inspect(raw,assets,expected_config,consumed=48894):
 rows,all_blobs,_=archive(raw);blobs={}
 if len(assets)!=2:raise ValueError('fixed two assets')
 for expected in assets:
  found=[row for row in rows if row['name']==expected['name']]
  if len(found)!=1 or found[0]!=expected:raise ValueError('immutable inventory')
  b=all_blobs[expected['name']]
  if len(b)>(4096 if expected['name'].endswith('.json') else 2097152) or hashlib.sha256(b).hexdigest()!=expected['SHA256']:raise ValueError('asset bound/identity')
  blobs[expected['name']]=b
 config_name,gzip_name=[r['name'] for r in assets];rawconfig=scalar(blobs[config_name].decode('utf8'));config=scalar(json.loads(rawconfig,object_pairs_hook=pairs_hook,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite'))));plain=expand(blobs[gzip_name]);t=table(plain,consumed)
 if not isinstance(config,dict) or not isinstance(expected_config,dict):raise ValueError('configuration type')
 result=dict(assets=[dict(name=r['name'],bytes=len(blobs[r['name']]),SHA256=hashlib.sha256(blobs[r['name']]).hexdigest()) for r in assets],architecture=config,pinned_model_cfg=expected_config,architecture_exact_equal=serial(config)==serial(expected_config),architecture_different_top_level_keys=sorted(k for k in set(config)|set(expected_config) if k not in config or k not in expected_config or serial(config[k])!=serial(expected_config[k])),tokenizer=t,vocabulary_structure_ready=t['vocabulary_slots']==514+consumed,shared_zlib_JSON_SHA_primitives_limit_independence=True)
 return result,blobs,plain
