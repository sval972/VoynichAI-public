import hashlib
from tools.E896_common import local
from tools.E991_input_B import strict,unpack
from tools.E997_language_B import validate

def certificate(model,entry):
 if type(entry)!=dict or type(entry.get('witness'))!=dict:raise ValueError('certificate object')
 mapping=entry['mapping'];saved=entry['witness']
 for field in ['words','rule_ids','emissions','cipher_spans']:
  if type(saved.get(field))!=list:raise ValueError('witness sequence frame')
 if type(saved.get('output'))!=str:raise ValueError('witness output type')
 for span in saved['cipher_spans']:
  if type(span)!=list or len(span)!=2 or type(span[0])!=int or type(span[1])!=int:raise ValueError('span integer frame')
 decoded=[model['plaintext_alphabet'][mapping[c]]for c in model['ciphertext']];by_id={r['id']:r for r in model['rules']};by_id['ID']={'u':'','v':'','w':''};lengths=[len(saved[k])for k in ['words','rule_ids','emissions','cipher_spans']]
 if len(set(lengths))!=1:raise ValueError('original parallel witness')
 prefix='';cursor=0
 for i in range(lengths[0]):
  word=saved['words'][i];r=by_id[saved['rule_ids'][i]];emitted=saved['emissions'][i];span=saved['cipher_spans'][i];cut=len(word)-len(r['u'])
  if word not in model['words']or cut<len(prefix)or word[:len(prefix)]!=prefix or word[cut:]!=r['u']:raise ValueError('original input equation')
  wanted=word[len(prefix):cut]+r['w'];end=cursor+len(wanted)
  if wanted!=emitted or span!=[cursor,end]or list(wanted)!=decoded[cursor:end]or len(wanted)==0 and not(prefix and not r['v']):raise ValueError('original emitted equation/rank')
  prefix=r['v'];cursor=end
 if prefix!=''or cursor!=len(decoded)or list(saved['output'])!=decoded:raise ValueError('original terminal')

def read_all(spec):
 packet={};frames={}
 for key in sorted(spec['inputs']):
  d=spec['inputs'][key];raw=local(d['path']).read_bytes()
  if len(raw)>spec['raw_cap']:raise ValueError('raw cap')
  if key!='model':
   body,members,padding=unpack(raw,spec['decoded_cap']);end=body.find(b'\n')
   if end<0 or end+1!=len(body)or len(body)>spec['line_cap']:raise ValueError('one complete bounded record')
  else:body=raw
  packet[key]=strict(body);frames[key]={'raw_bytes':len(raw),'raw_SHA256':hashlib.sha256(raw).hexdigest(),'decoded_bytes':len(body),'decoded_SHA256':hashlib.sha256(body).hexdigest()}
 model=packet['model'];entries=[packet['reference'],packet['alternative']];maps=[]
 if type(model)!=dict:raise ValueError('model object')
 for entry in entries:
  if type(entry)!=dict:raise ValueError('key record')
  maps.append(entry['mapping'])
 validate(model,maps);e=spec['expected']
 for field,count in [('words',e['words']),('rules',e['rules']),('plaintext_alphabet',e['alphabet']),('ciphertext',e['ciphertext'])]:
  if len(model[field])!=count:raise ValueError('complete expected model')
 for entry in entries:
  if len(entry['mapping'])!=e['labels']:raise ValueError('map count')
  certificate(model,entry)
 return model,maps,frames
