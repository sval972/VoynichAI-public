import gzip,hashlib
from tools.E896_common import local
from tools.E844_io import decode
from tools.E997_language_A import frame
from tools.E997_direct_membership import original_certificate

def read_all(spec):
 values={};frames={}
 for key,d in spec['inputs'].items():
  raw=local(d['path']).read_bytes()
  if len(raw)>spec['raw_cap']:raise ValueError('raw cap')
  if key=='model':body=raw;values[key]=decode(body)
  else:
   with gzip.open(local(d['path']),'rb')as f:body=f.read(spec['decoded_cap']+1)
   if len(body)>spec['decoded_cap']or not body.endswith(b'\n')or len(body)>spec['line_cap']or body.count(b'\n')!=1:raise ValueError('complete one-row gzip frame')
   values[key]=decode(body)
  frames[key]=dict(raw_bytes=len(raw),raw_SHA256=hashlib.sha256(raw).hexdigest(),decoded_bytes=len(body),decoded_SHA256=hashlib.sha256(body).hexdigest())
 model=values['model'];entries=[values['reference'],values['alternative']]
 if type(model)is not dict:raise ValueError('model object')
 for entry in entries:
  if type(entry)is not dict or type(entry.get('witness'))is not dict:raise ValueError('certificate record')
  w=entry['witness']
  if any(type(w.get(k))is not list for k in ['words','rule_ids','emissions','cipher_spans'])or type(w.get('output'))is not str or any(type(span)is not list or len(span)!=2 or any(type(x)is not int for x in span)for span in w['cipher_spans']):raise ValueError('strict original witness frame')
 keys=[entry['mapping']for entry in entries];frame(model,keys);e=spec['expected']
 if {k:len(model[f])for k,f in [('words','words'),('rules','rules'),('alphabet','plaintext_alphabet'),('ciphertext','ciphertext')]}!={k:e[k]for k in ['words','rules','alphabet','ciphertext']}or any(len(key)!=e['labels']for key in keys):raise ValueError('whole fixed model counts')
 for entry in entries:original_certificate(model,entry)
 return model,keys,frames
