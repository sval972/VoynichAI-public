from tools import LR157_io as io
from tools.LR157_reference import EXPECTED,entity_ready
HEADERS={'User-Agent':'VoynichAI bounded pinned model card and configuration research','Accept':'text/plain,application/json','Accept-Encoding':'identity'}
def retained(out,raw,index):
 r=io.read(out+f'/receipt_{index:02}.json');assert r['index']==index and r['url']==EXPECTED[index] and r['method']=='GET' and r['request_attempts']==1 and r['headers_sent']==HEADERS and r['redirects_followed']==0 and r['credentials_or_cookies'] is False and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY';b=b''
 if r['body_path'] is not None:
  assert r['body_path']==raw+f'/{index:02}_entity.bin';b=io.local(r['body_path']).read_bytes();assert len(b)==r['bytes']<=[65536,16384][index] and io.sha(r['body_path'])==r['sha256']
 s=r.get('stream')
 if s:
  assert s['retained_bytes']==len(b) and s['sha256']==r['sha256'] and io.sha(s['error_graph_path'])==s['error_graph_sha256'] and s['automatic_retry'] is False and s['unclassified_error_fragments_appended_to_entity'] is False and s['strict_wire_framing_validation_claimed'] is False
 if r.get('outer_error_graph'):assert r['outer_error_graph']['path']==raw+f'/{index:02}_outer_error.json' and io.sha(r['outer_error_graph']['path'])==r['outer_error_graph']['sha256']
 return r,b
def audit(out,raw,index):
 r,b=retained(out,raw,index);io.write(out+f'/entity_{index:02}_audit.json',dict(utc=io.now(),index=index,ready=entity_ready(r,b,index),receipt_sha256=io.sha(out+f'/receipt_{index:02}.json'),body_bytes=len(b),body_sha256=__import__('hashlib').sha256(b).hexdigest(),no_JSON_metadata_parse=True));print('entity check complete')
