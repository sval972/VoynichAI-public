from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E901_io import read,write,sha,now,BASE,guard
guard('OP_E901_final_v1');a=read(BASE+'/independent_audit.json')
summary={k:a[k] for k in ['P0','P1','prediction_pass','prediction_was_unblinded_documentary_reconciliation','gates','producer_checks','reference_checks','facts','current_raw_frame_identity','independent_botany_or_native_meaning_established','all_owned_children_ended']}
text=json.dumps(summary,ensure_ascii=True,indent=2)+'\n'
assert len(text)<=5000
root=R/BASE/'reading';root.mkdir(exist_ok=False)
(root/'projection.txt').write_bytes(text.encode('ascii'))
write(BASE+'/reading/intent.json',dict(utc=now(),audit_SHA256=sha(BASE+'/independent_audit.json'),
    projection_SHA256=sha(BASE+'/reading/projection.txt'),scalars=len(text),cap=5000,
    one_authored_metadata_summary_not_new_source_view=True))
print('One bounded E901 authored summary prepared; not yet read.')
