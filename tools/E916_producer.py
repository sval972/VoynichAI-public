"""A strict old-witness contract then registered methods-link derivation."""
import re
from tools.E916_named import analyze
def normalize(v,role):
 keys={'role','entity_bytes','entity_SHA256','status','error_type','metadata'}
 if type(v)is not dict or set(v)!=keys or v['role']!=role or role not in ['producer','reference']:raise ValueError('envelope/role')
 if v['status']!='NAMED_WEBSITE_HTML_METADATA'or v['error_type']is not None:raise ValueError('old status')
 if type(v['entity_bytes'])is not int or not 0<=v['entity_bytes']<=2097152 or type(v['entity_SHA256'])is not str or re.fullmatch('[0-9a-f]{64}',v['entity_SHA256'])is None:raise ValueError('old entity')
 m=v['metadata']
 if type(m)is not dict or 'blocks'not in m or 'identity_block_indices'not in m:raise ValueError('metadata')
 rows=m['blocks'];ids=m['identity_block_indices']
 if type(rows)is not list or len(rows)>4096 or type(ids)is not list or len(ids)>4096:raise ValueError('block/identity cap')
 for n,r in enumerate(rows):
  if type(r)is not dict or set(r)!={'index','kind','complete','parsed_text','text','raw_href'}:raise ValueError('block keys')
  if type(r['index'])is not int or r['index']!=n or r['kind']not in ['title','h1','h2','h3','h4','p','li','a']or type(r['complete'])is not bool:raise ValueError('block type/order')
  if any(type(r[k])is not str or len(r[k])>16384 for k in ['parsed_text','text'])or r['text']!=' '.join(r['parsed_text'].split()):raise ValueError('derived text')
  if r['raw_href']is not None and(type(r['raw_href'])is not str or len(r['raw_href'])>2097152):raise ValueError('href')
 if any(type(n)is not int or not 0<=n<len(rows)for n in ids)or len(set(ids))!=len(ids):raise ValueError('identity refs')
 if any(not rows[n]['complete']or rows[n]['kind']not in ['title','h1','h2','h3','h4']for n in ids):raise ValueError('identity premise')
 return dict(source_entity_SHA256=v['entity_SHA256'],source_identity_block_indices=ids,**analyze(m))
