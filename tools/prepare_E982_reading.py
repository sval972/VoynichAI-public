from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E982_io as io
io.permit();io.guard('OP_E982_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
p=a['projection'];summary=dict(scope='E982',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],opaque_integrity_projection=None if p is None else{k:p[k]for k in ['archive_SHA256','member_count','measured_total_bytes','member_manifest_SHA256','all_local_headers_sizes_CRCs_verified','E981_complete45_prediction','no_text_decoding_or_corpus_admission']},original_machine_final_SHA256=io.sha(io.BASE+'/independent_audit.json'),new_network_requests=0,participant_body_text_decoded_or_human_displayed=False,corpus_or_model_admission=False,E981_original_reading_repaired=False)
body=json.dumps(summary,sort_keys=True,indent=2,ensure_ascii=True)+'\n';assert len(body)<=4096 and body.isascii()
folder=io.BASE+'/reading';io.local(folder).mkdir(exist_ok=False);file=folder+'/common_ascii.txt';io.local(file).open('xb').write(body.encode('ascii'))
io.write(folder+'/intent.json',dict(utc=io.now(),path=file,SHA256=io.sha(file),ASCII_scalars=len(body),one_original_display=True,no_old_projection_or_member_metadata_replay=True,plaintext_display=False))
print('E982 new integrity-only common human projection prepared; no member table or body text.')
