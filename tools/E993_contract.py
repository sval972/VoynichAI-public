from tools.E991_contract import pins as base_pins
from tools.E896_common import local,sha
def pins(s):
 if type(s)is not dict or set(s)!={'version','base_source_spec','reference_ledgers','projection_scalar_cap','ledger_cap','no_source_text_or_character_count_table_output'}or s['version']!='E993_CHARACTER_COUNT_CERTIFICATE_V1' or type(s['projection_scalar_cap'])is not int or s['projection_scalar_cap']!=4096 or type(s['ledger_cap'])is not int or s['ledger_cap']!=96*2**20 or s['no_source_text_or_character_count_table_output']is not True:raise ValueError('source contract')
 result=base_pins(s['base_source_spec']);refs=s['reference_ledgers']
 if type(refs)is not dict or set(refs)!={'producer','reference'}:raise ValueError('reference roles')
 for r in refs.values():
  if type(r)is not dict or set(r)!={'path','bytes','sha256','decoded_bytes','decoded_sha256','records'}or type(r['path'])is not str:raise ValueError('reference frame')
  for key,limit in [('bytes',16*2**20),('decoded_bytes',256*2**20),('records',100000)]:
   if type(r[key])is not int or not 0<=r[key]<=limit:raise ValueError('reference bounds')
  for key in ['sha256','decoded_sha256']:
   if type(r[key])is not str or len(r[key])!=64 or any(c not in '0123456789abcdef'for c in r[key]):raise ValueError('reference hash')
  if r['path']in result or local(r['path']).stat().st_size!=r['bytes']or sha(r['path'])!=r['sha256']or r['records']!=s['base_source_spec']['expected_records']:raise ValueError('reference identity')
  result[r['path']]=r['sha256']
 return result

def frame(reader,descriptor):
 value=reader.frame()
 if any(value[k]!=descriptor[v]for k,v in [('decoded_bytes','decoded_bytes'),('decoded_SHA256','decoded_sha256'),('records','records')]):raise ValueError('reference decoded receipt')
 return value
