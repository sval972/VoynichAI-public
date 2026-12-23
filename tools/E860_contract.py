import io,zipfile,gzip,json,hashlib
from tools.E844_io import decode,scalar

def canonical(v):return json.dumps(v,sort_keys=True,ensure_ascii=True,allow_nan=False,separators=(',',':')).encode('ascii')
def digest(v):return hashlib.sha256(canonical(v)).hexdigest()

def unpack(raw,assets):
 if len(raw)>2097152 or len(assets)!=2:raise ValueError('wheel bounds')
 blobs={}
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  for row in assets:
   fs=[f for f in z.infolist() if f.orig_filename==row['name']]
   if len(fs)!=1:raise ValueError('fixed member')
   f=fs[0]
   if (f.header_offset,f.compress_type,f.flag_bits,f.file_size,f.compress_size,format(f.CRC,'08x'))!=(row['local_header_offset'],row['compression'],row['flags'],row['uncompressed_bytes'],row['compressed_bytes'],row['CRC32']) or f.file_size>(4096 if row['name'].endswith('.json') else 2097152):raise ValueError('member identity/bounds')
   with z.open(f) as stream:b=stream.read(f.file_size+1)
   if len(b)!=f.file_size or hashlib.sha256(b).hexdigest()!=row['SHA256']:raise ValueError('member bytes')
   blobs[row['name']]=b
 return blobs

def expand(raw):
 if len(raw)>2097152:raise ValueError('gzip input bound')
 # GzipFile alone permits concatenation; a separate framing check refuses it.
 import zlib
 d=zlib.decompressobj(31);check=d.decompress(raw,8388609)
 if not d.eof or d.unused_data or d.unconsumed_tail or len(check)>8388608:raise ValueError('single bounded gzip stream')
 with gzip.GzipFile(fileobj=io.BytesIO(raw)) as f:plain=f.read(8388609)
 if len(plain)>8388608 or plain!=check:raise ValueError('gzip output bound/agreement')
 return plain

def table(plain,consumed=48894):
 if len(plain)>8388608:raise ValueError('plain cap')
 s=scalar(plain.decode('utf8',errors='strict'));lines=s.split('\n')
 if len(lines)>300000 or any(len(x)>1024 for x in lines) or len(lines)<consumed+1:raise ValueError('line/prefix bounds')
 pairs=[tuple(x.split()) for x in lines[1:consumed+1]]
 if any(len(x)!=2 for x in pairs) or len(set(pairs))!=consumed:raise ValueError('merge pair structure/duplicate')
 order=list(range(33,127))+list(range(161,173))+list(range(174,256));chars=order.copy();n=0
 for b in range(256):
  if b not in order:order.append(b);chars.append(256+n);n+=1
 seed=dict(zip(order,map(chr,chars)));values=list(seed.values());vocab=values+[x+'</w>' for x in values]+[''.join(x) for x in pairs]+['<start_of_text>','<end_of_text>'];expected=514+consumed
 if len(vocab)!=expected or len(set(vocab))!=expected:raise ValueError('vocabulary slot collision')
 return dict(header=lines[0],plain_bytes=len(plain),plain_SHA256=hashlib.sha256(plain).hexdigest(),LF_split_rows=len(lines),postheader_rows=len(lines)-1,consumed_merge_rows=consumed,unconsumed_postheader_rows=len(lines)-1-consumed,vocabulary_slots=len(vocab),unique_vocabulary_strings=len(set(vocab)),consumed_pairs_SHA256=digest(pairs),vocabulary_slots_SHA256=digest(vocab),seed_mapping_SHA256=digest([[i,seed[i]] for i in range(256)]),merge_words_not_displayed=True)

def inspect(raw,assets,expected_config,consumed=48894):
 blobs=unpack(raw,assets);config_name,gzip_name=[r['name'] for r in assets];config=decode(blobs[config_name]);plain=expand(blobs[gzip_name]);t=table(plain,consumed)
 if type(config)is not dict or type(expected_config)is not dict:raise ValueError('architecture object')
 equality=canonical(config)==canonical(expected_config)
 result=dict(assets=[dict(name=r['name'],bytes=len(blobs[r['name']]),SHA256=hashlib.sha256(blobs[r['name']]).hexdigest()) for r in assets],architecture=config,pinned_model_cfg=expected_config,architecture_exact_equal=equality,architecture_different_top_level_keys=sorted(k for k in set(config)|set(expected_config) if k not in config or k not in expected_config or canonical(config[k])!=canonical(expected_config[k])),tokenizer=t,vocabulary_structure_ready=t['vocabulary_slots']==514+consumed,shared_zlib_JSON_SHA_primitives_limit_independence=True)
 return result,blobs,plain
