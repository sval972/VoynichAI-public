from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E985_io as io
io.permit();io.guard('OP_E985_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['all_owned_children_ended']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
p=a['projection'];window=None;local=[];root=io.read(io.SOURCE)['actual_local_only_root']
if p is not None and p['prediction_pass']is True:
 for role in ['producer','reference']:
  meta=io.read(io.BASE+'/run/'+role+'_diagnostics.json')['local_window'];assert meta['actual_source_view_local_only']and meta['path'].startswith(root+'/')and io.sha(meta['path'])==meta['SHA256']==p['fixed_window']['window_UTF8_SHA256'];local.append(meta)
 assert io.local(local[0]['path']).read_bytes()==io.local(local[1]['path']).read_bytes();raw=io.local(local[0]['path']).read_bytes();window=raw.decode('utf8');assert len(window)==p['fixed_window']['window_scalars']
 common=root+'/common_window_utf8.txt';io.local(common).open('xb').write(raw);local.append(dict(path=common,bytes=len(raw),SHA256=io.sha(common),actual_source_view_local_only=True))
value=dict(scope='E985',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],frame=p,UTF8_fixed_source_window=window,source_not_executed=True,all_code_examples_conservatively_quarantined=True)
text=json.dumps(value,ensure_ascii=True,indent=2)+'\n';assert len(text)<=8192
file=root+'/common_projection_ascii.txt';io.local(file).open('xb').write(text.encode('ascii'));local.append(dict(path=file,bytes=len(text),SHA256=io.sha(file),actual_source_view_local_only=True))
io.local(io.BASE+'/reading').mkdir(exist_ok=False);io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),projection_path=file,projection_SHA256=io.sha(file),projection_ASCII_scalars=len(text),source_window_present=window is not None,common_window_path=root+'/common_window_utf8.txt'if window is not None else None,local_only_views=local,original_once=True,omitted_source_prefix_suffix_human_CLOSED=True,no_source_content_in_tracked_metadata=True))
print('E985 one original source-window view prepared in ignored local cache; tracked intent contains metadata only.')
