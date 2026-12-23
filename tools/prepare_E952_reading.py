from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E952_io as io
io.guard('OP_E952_window_v1');a=io.read(io.BASE+'/window_audit.json');v={k:a.get(k)for k in ['P0','P1','window_ready','metadata','all_owned_children_ended','same_PDF_single_human_semantics_not_independent_truth']};s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n';assert len(s)<=io.read(io.REG)['summary_scalar_cap'];io.local(io.BASE+'/reading').mkdir(exist_ok=False);p=io.BASE+'/reading/projection.txt';io.local(p).open('xb').write(s.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),window_audit_SHA256=io.sha(io.BASE+'/window_audit.json'),projection_path=p,projection_SHA256=io.sha(p),projection_scalars=len(s),whole_both_windows=bool(a['window_ready']),original_once=True,no_other_page_or_extra_sourcebody=True));print('E952 original both-section-windows projection prepared, not read.')
