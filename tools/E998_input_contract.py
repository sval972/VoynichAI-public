from tools.E896_common import local,sha

CAPS=dict(raw_cap=2**21,decoded_cap=8*2**20,line_cap=2**20,record_cap=100000,NFA_state_cap=200000,NFA_arc_cap=2000000,product_state_cap=65536,subset_move_cap=1114112,macro_candidate_cap=5000000,ledger_cap=96*2**20,actor_seconds=300)

def pins(s):
 if type(s)is not dict or set(s)!={'version','inputs','expected','no_native_input','no_new_key_search'}|set(CAPS)or s['version']!='E998_REFERENCE_ONLY_LANGUAGE_V1'or s['no_native_input']is not True or s['no_new_key_search']is not True:raise ValueError('source spec')
 if any(type(s[k])is not int or s[k]!=v for k,v in CAPS.items()):raise ValueError('fixed caps')
 e=s['expected'];fields={'words','rules','alphabet','labels','ciphertext','macro_rows','pending_states','macro_edges_by_key'}
 if type(e)is not dict or set(e)!=fields or any(type(e[k])is not int or not 0<=e[k]<=100000 for k in fields-{'macro_edges_by_key'})or e['pending_states']<1:raise ValueError('expected frame')
 if type(e['macro_edges_by_key'])is not list or len(e['macro_edges_by_key'])!=2 or any(type(n)is not int or n<0 for n in e['macro_edges_by_key'])or sum(e['macro_edges_by_key'])!=e['macro_rows']:raise ValueError('expected macro partition')
 d=s['inputs']
 if type(d)is not dict or set(d)!={'model','reference','alternative','macro_A','macro_B'}:raise ValueError('source slots')
 out={}
 for item in d.values():
  if type(item)is not dict or set(item)!={'path','bytes','sha256'}or type(item['path'])is not str or type(item['bytes'])is not int or not 0<=item['bytes']<=s['raw_cap']or type(item['sha256'])is not str or len(item['sha256'])!=64 or any(c not in '0123456789abcdef'for c in item['sha256']):raise ValueError('descriptor')
  if item['path']in out or local(item['path']).stat().st_size!=item['bytes']or sha(item['path'])!=item['sha256']:raise ValueError('raw identity')
  out[item['path']]=item['sha256']
 if d['macro_A']['sha256']!=d['macro_B']['sha256']or d['macro_A']['bytes']!=d['macro_B']['bytes']:raise ValueError('fixed equal old macro bytes premise')
 return out

def text_spec(s):return dict(inputs={k:s['inputs'][k]for k in ['model','reference','alternative']},expected={k:s['expected'][k]for k in ['words','rules','alphabet','labels','ciphertext']},raw_cap=s['raw_cap'],decoded_cap=s['decoded_cap'],line_cap=s['line_cap'])

def unchanged(before):
 for p,h in before.items():
  if sha(p)!=h:raise ValueError('source changed')
