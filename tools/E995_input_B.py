import hashlib
from tools.E896_common import local
from tools.E991_input_B import strict,unpack
def read_all(spec):
 values={};frames={}
 for key in sorted(spec['inputs']):
  item=spec['inputs'][key];raw=local(item['path']).read_bytes()
  if len(raw)>spec['input_byte_cap']:raise ValueError('input cap')
  is_lines=key in ['questions','resources','old_neighbor_cache','old_question_outcomes']
  if key in ['questions','resources']:body,members,padding=unpack(raw,spec['decoded_gzip_cap'])
  else:body=raw
  if len(body)>spec['decoded_gzip_cap']:raise ValueError('decoded cap')
  if is_lines:
   cursor=0;records=[]
   while cursor<len(body):
    end=body.find(b'\n',cursor)
    if end<0 or end+1-cursor>spec['JSONL_line_cap']or len(records)>=spec['record_cap']:raise ValueError('line/count frame')
    records.append(strict(body[cursor:end+1]));cursor=end+1
   values[key]=records;count=len(records)
  else:values[key]=strict(body);count=len(values[key])if type(values[key])in [list,dict]else None
  frames[key]={'raw_bytes':item['bytes'],'raw_SHA256':item['sha256'],'decoded_bytes':len(body),'decoded_SHA256':hashlib.sha256(body).hexdigest(),'records':count}
 return values,frames
