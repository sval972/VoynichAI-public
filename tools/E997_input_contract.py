from tools.E896_common import local,sha
from tools.E997_budget import defaults

def pins(spec):
 required={'version','inputs','expected','raw_cap','decoded_cap','line_cap','no_native_input','no_new_key_search'}|set(defaults())
 if type(spec)is not dict or set(spec)!=required or spec['version']!='E997_FIXED_PAIR_LANGUAGE_V1'or spec['no_native_input']is not True or spec['no_new_key_search']is not True:raise ValueError('spec frame')
 for k,v in dict(defaults(),raw_cap=2**21,decoded_cap=8*2**20,line_cap=2**20).items():
  if type(spec[k])is not int or spec[k]!=v:raise ValueError('fixed caps')
 expected=spec['expected']
 if type(expected)is not dict or set(expected)!={'words','rules','alphabet','labels','ciphertext'}or any(type(v)is not int or not 0<=v<=100000 for v in expected.values()):raise ValueError('expected counts')
 inputs=spec['inputs']
 if type(inputs)is not dict or set(inputs)!={'model','reference','alternative'}:raise ValueError('input slots')
 found={}
 for item in inputs.values():
  if type(item)is not dict or set(item)!={'path','bytes','sha256'}or type(item['path'])is not str or type(item['bytes'])is not int or not 0<=item['bytes']<=spec['raw_cap']or type(item['sha256'])is not str or len(item['sha256'])!=64 or any(c not in '0123456789abcdef'for c in item['sha256']):raise ValueError('descriptor')
  if item['path']in found or local(item['path']).stat().st_size!=item['bytes']or sha(item['path'])!=item['sha256']:raise ValueError('source identity')
  found[item['path']]=item['sha256']
 return found

def unchanged(before):
 for p,h in before.items():
  if sha(p)!=h:raise ValueError('source changed')
