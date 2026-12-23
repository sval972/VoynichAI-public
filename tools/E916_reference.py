"""B separately written source-contract validation; imports no producer."""
import string
from tools.E916_named_reference import analyze
def normalize(envelope,expected_role):
 if type(envelope)!=dict or set(envelope)!={'role','entity_bytes','entity_SHA256','status','error_type','metadata'}:raise ValueError('source keys')
 if expected_role not in ('producer','reference')or envelope['role']!=expected_role:raise ValueError('source role')
 if envelope['status']!='NAMED_WEBSITE_HTML_METADATA'or envelope['error_type']is not None:raise ValueError('source readiness')
 size=envelope['entity_bytes'];digest=envelope['entity_SHA256']
 if type(size)!=int or size<0 or size>2**21 or type(digest)!=str or len(digest)!=64 or any(c not in '0123456789abcdef'for c in digest):raise ValueError('entity identity')
 metadata=envelope['metadata']
 if type(metadata)!=dict or not {'blocks','identity_block_indices'}<=set(metadata):raise ValueError('metadata shape')
 records=metadata['blocks'];identity=metadata['identity_block_indices']
 if type(records)!=list or len(records)>4096 or type(identity)!=list or len(identity)>4096:raise ValueError('bounded records')
 for offset,record in enumerate(records):
  if type(record)!=dict or set(record)!={'index','kind','complete','parsed_text','text','raw_href'}:raise ValueError('record keys')
  if type(record['index'])!=int or record['index']!=offset or record['kind']not in ('title','h1','h2','h3','h4','p','li','a')or type(record['complete'])!=bool:raise ValueError('record identity')
  for key in ('parsed_text','text'):
   if type(record[key])!=str or len(record[key])>16384:raise ValueError('record text')
  if ' '.join(record['parsed_text'].split())!=record['text']:raise ValueError('collapse mismatch')
  if record['raw_href']is not None and(type(record['raw_href'])!=str or len(record['raw_href'])>2**21):raise ValueError('record href')
 seen=[]
 for index in identity:
  if type(index)!=int or index<0 or index>=len(records)or index in seen:raise ValueError('identity reference')
  seen.append(index)
  if not records[index]['complete']or records[index]['kind']not in ('title','h1','h2','h3','h4'):raise ValueError('identity status')
 derived=analyze(metadata)
 return dict(source_entity_SHA256=digest,source_identity_block_indices=identity,**derived)
