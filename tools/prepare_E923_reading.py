from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E923_io as io
def render(a):
 m=a['metadata'];v=dict(stage=a['stage'],source=a['source'],all_owned_children_ended=a['all_owned_children_ended'],acquisition_summary=a.get('acquisition_summary'))
 v['metadata']=None if m is None else{k:m[k]for k in ['text_window','full_text_scalars','window_scalars','unread_remainder_scalars','full_text_UTF8_SHA256','window_UTF8_SHA256','unread_remainder_UTF8_SHA256','public_complete_anchor_count','displayed_links','source_order_not_DOM_or_raw_orthography','shared_HTMLParser']}
 s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if len(s)>(4000 if m is None else 128000):raise ValueError('projection cap, no shorter rerender')
 return s
if __name__=='__main__':
 io.guard('OP_E923_pre_read_v1');a=io.read(io.BASE+'/pre_read_audit.json');s=render(a);io.local(io.BASE+'/reading').mkdir(exist_ok=False)
 with io.local(io.BASE+'/reading/projection.txt').open('xb')as f:f.write(s.encode('ascii'))
 io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/pre_read_audit.json'),projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),projection_scalars=len(s),original_once=True))
 print('E923 original bounded projection prepared, unread.')
