from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E937_io as io
def render(a):
 m=a['metadata'];out=dict(stage=a['stage'],source=a.get('source'),all_owned_children_ended=a['all_owned_children_ended'])
 if m is None:out['metadata']=None
 else:out['metadata']={k:m[k]for k in ['text_window','full_text_scalars','window_scalars','unread_remainder_scalars','full_text_UTF8_SHA256','window_UTF8_SHA256','unread_remainder_UTF8_SHA256','public_complete_anchor_count','displayed_links','source_order_not_DOM_or_raw_orthography','shared_HTMLParser']}
 text=json.dumps(out,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if len(text)>(2000 if m is None else 128000):raise ValueError('original projection cap, no shorter rerender')
 return text
def actual():
 io.guard('OP_E937_pre_read_v1');a=io.read(io.BASE+'/pre_read_audit.json');text=render(a);io.local(io.BASE+'/reading').mkdir(exist_ok=False)
 with io.local(io.BASE+'/reading/projection.txt').open('xb')as f:f.write(text.encode('ascii'))
 io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/pre_read_audit.json'),projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),
  projection_scalars=len(text),original_once=True,text_window_scalars=a['metadata']['window_scalars']if a['metadata']else 0,
  unread_remainder_scalars=a['metadata']['unread_remainder_scalars']if a['metadata']else None,no_source_remainder_expansion=True))
 print('E937 original bounded text/link metadata or non-body outcome projection prepared, not read.')
if __name__=='__main__':actual()
