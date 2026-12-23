from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1001_io as io
io.permit();io.guard('OP_E1001_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['all_owned_children_ended']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
v={k:a[k]for k in ['P0','P1','prediction_pass','projection','complete_count_ledger_bytes_identical','common_completed_prefix_counts_identical','last_completed_depths','actor_statuses','censor_or_refusal_reasons']};s=json.dumps(v,ensure_ascii=True,separators=(',',':'))+'\n';assert len(s)<=4096
io.local(io.BASE+'/reading').mkdir(exist_ok=False);p=io.BASE+'/reading/common_ascii.txt';io.local(p).open('xb').write(s.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),path=p,SHA256=io.sha(p),ASCII_scalars=len(s),once=True,no_message_source_words_or_subset_listing=True));print('E1001 bounded aggregate count/censor view prepared.')
