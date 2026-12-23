import gzip,hashlib
from tools.E896_common import local
from tools.E844_io import decode
def read_all(spec):
 values={};frames={}
 for key,source in spec['inputs'].items():
  path=local(source['path']);lines=key in ['questions','resources','old_neighbor_cache','old_question_outcomes'];compressed=key in ['questions','resources'];digest=hashlib.sha256();size=0;rows=[]
  if lines:
   handle=gzip.open(path,'rb')if compressed else path.open('rb')
   with handle as f:
    while True:
     raw=f.readline(spec['JSONL_line_cap']+1)
     if not raw:break
     if len(raw)>spec['JSONL_line_cap']or not raw.endswith(b'\n'):raise ValueError('JSONL frame')
     size+=len(raw)
     if size>spec['decoded_gzip_cap']or len(rows)>=spec['record_cap']:raise ValueError('decoded rows cap')
     digest.update(raw);rows.append(decode(raw))
   values[key]=rows;count=len(rows)
  else:
   raw=path.read_bytes()
   if len(raw)>spec['input_byte_cap']:raise ValueError('JSON cap')
   digest.update(raw);size=len(raw);values[key]=decode(raw);count=len(values[key])if type(values[key])in [list,dict]else None
  frames[key]=dict(raw_bytes=source['bytes'],raw_SHA256=source['sha256'],decoded_bytes=size,decoded_SHA256=digest.hexdigest(),records=count)
 return values,frames
