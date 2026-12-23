from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1074_partial_preservation import check
assert check();a=read('results/E1080/v1/independent_audit.json');assert a['primary']is True and a['complete_ledgers_identical']
assert read('results/E1080/v1/reading/return.json')['status']=='COMPLETE'and read('results/E1080/report_artifact_manifest.json')['status']=='pass'
targets=[]
for item in a['projection']['summary']['selected_pair']:
    p=item['metadata'];role=item['role'];url=p['image_body_id'];out='data/metadata/E1081_'+role+'_image_source_history.json'
    subprocess.run([sys.executable,'-B','-X','utf8',str(R/'tools/lookup_source_history.py'),'--url',url,'--output',out],cwd=R,check=True)
    targets.append(dict(role=role,target_folio=item['target_folio'],url=url,expected_dimensions=[p['image_body_width'],p['image_body_height']],declared_canvas_dimensions=[p['canvas']['width'],p['canvas']['height']],canvas_id=p['canvas']['id'],canvas_index=p['canvas']['index'],raw_canvas_label=p['canvas']['label'],history=out,prior_known_exposure='E1078 catalogue incipit/cover priming; E1080 exact pair metadata only; no acquired Segar image or pixel view'))
assert [(t['role'],t['target_folio'])for t in targets]==[('ENGLISH','1v'),('CHARACTERY','2r')]
write('data/metadata/E1081_fixed_pair_identity_pre_review.json',dict(utc=now(),targets=targets,parent_audit_SHA256=sha('results/E1080/v1/independent_audit.json'),parent_closure_SHA256=sha('results/E1080/report_artifact_manifest.json'),image_GETs_or_views=0,no_source_URL_construction=True))
print('E1081 both exact fixed pair image URL histories saved before registration; no request or pixels.')
