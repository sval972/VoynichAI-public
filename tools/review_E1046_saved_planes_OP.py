from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
seal=read('results/E1045/report_artifact_manifest.json');audit='results/E1045/v1/independent_audit.json';assert sha(audit)==seal['hashes'][audit];a=read(audit);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is False and a['secondary_prediction_pass']is True
inputs={}
for role in ['A','B']:
 worker='results/E1045/v1/run/'+role+'.json';assert sha(worker)==seal['hashes'][worker];v=read(worker);assert v['status']=='COMPLETE';inputs[role]={}
 for name in ['features','predictions']:
  d=v['ledgers'][name]
  for key in ['path','receipt']:assert sha(d[key])==d[key+'_SHA256']==seal['hashes'][d[key]]
  receipt=read(d['receipt']);assert receipt['status']=='COMPLETE'and receipt['rows']==7760;inputs[role][name]=dict(d,rows=receipt['rows'],decoded_SHA256=receipt['decoded_SHA256'])
history='data/metadata/E1046_saved_plane_history.json';h=inputs['A']['features']['decoded_SHA256'];subprocess.run([sys.executable,'-B','-X','utf8','tools/lookup_source_history.py','--sha256',h,'--output',history],cwd=R,check=True)
write('data/metadata/E1046_saved_plane_review.json',dict(utc=now(),source='E1045 full saved TRAIN feature and prediction ledgers',source_seal_SHA256=sha('results/E1045/report_artifact_manifest.json'),source_audit_SHA256=sha(audit),inputs=inputs,known_source_prediction=False,known_source_correct=3434,known_records=7760,known_supported=7730,known_unsupported=30,prior_role='REUSED_PROVIDER_LABEL_TRAIN_DEVELOPMENT_NOT_PHYSICAL_TRUTH',no_source_payload_coordinate_or_feature_ledger_decoding=True,new_metadata_history_lookup=history,misses_not_first_use_independence_or_pristine=True,closed_inputs=['providerTEST bodies','native bodies','E1043 private overcap return','all closed source/view/model rescues'],proposed_diagnostic_not_new_classifier=True))
print('E1046 saved-input identity/history reviewed; no feature/prediction body decoded or diagnostic run.')
