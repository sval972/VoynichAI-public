from tools.E896_common import local,sha
def pins(s):
 fields={'version','sources','expected_records','expected_accepted','expected_excluded','expected_classes','expected_spans','original_XML_bytes','decoded_stream_cap','JSONL_line_cap','record_cap','DP_cell_cap','universal_D_cap','ledger_cap','projection_scalar_cap','no_source_text_or_coordinate_human_view_or_request'}
 if type(s)is not dict or set(s)!=fields or s['version']!='E991_EDITORIAL_ALIGNMENT_CONTROL_V1':raise ValueError('spec')
 fixed={'decoded_stream_cap':256*2**20,'JSONL_line_cap':2**20,'record_cap':100000,'DP_cell_cap':1000000,'universal_D_cap':4096,'ledger_cap':96*2**20,'projection_scalar_cap':4096}
 if any(type(s[k])is not int or s[k]!=v for k,v in fixed.items())or s['no_source_text_or_coordinate_human_view_or_request']is not True:raise ValueError('fixed limits')
 for key in ['expected_records','expected_accepted','expected_excluded','expected_spans','original_XML_bytes']:
  if type(s[key])is not int or s[key]<0:raise ValueError('expected counts')
 if s['expected_records']>s['record_cap']or s['expected_accepted']+s['expected_excluded']!=s['expected_records']or not 0<s['original_XML_bytes']<=16*2**20:raise ValueError('count frame')
 c=s['expected_classes']
 if type(c)is not dict or set(c)!={'unchanged','marked_changed','marked_unchanged'}or any(type(v)is not int or v<0 for v in c.values())or sum(c.values())!=s['expected_accepted']:raise ValueError('class frame')
 if type(s['sources'])is not list or len(s['sources'])!=2:raise ValueError('two streams')
 out={}
 for v in s['sources']:
  if type(v)is not dict or set(v)!={'path','bytes','sha256'}or type(v['path'])is not str or type(v['bytes'])is not int or not 0<=v['bytes']<=16*2**20 or type(v['sha256'])is not str or len(v['sha256'])!=64 or any(ch not in '0123456789abcdef'for ch in v['sha256']):raise ValueError('source descriptors')
  p=local(v['path'])
  if p.stat().st_size!=v['bytes']or sha(v['path'])!=v['sha256']:raise ValueError('source pin')
  if v['path']in out:raise ValueError('distinct source paths')
  out[v['path']]=v['sha256']
 return out
def unchanged(p):
 for name,h in p.items():
  if sha(name)!=h:raise ValueError('changed source')
