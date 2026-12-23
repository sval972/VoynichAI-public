from pathlib import Path
import sys,json,hashlib,urllib.parse
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E511_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E511_output_binding_v1.json')['bindings']);o=Path('results/E511/v1');cases=load(o/'cases.json');receipts=load(o/'receipts.json');bytechecks=0
for r in receipts:
 if r['status']=='pass_source':b=Path(r['raw_path']).read_bytes();assert len(b)==r['received_bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'];bytechecks+=len(b)
for i,(folder,c) in enumerate(zip(p['folders'],cases)):
 assert c['case']==i and c['folder']==folder and folder['role']=='PRIOR_TRAIN';listing=[r for r in receipts if r['tag']==f'case_{i}_listing'];assert len(listing)==1 and listing[0]['url'].endswith('?ref='+folder['commit'])
 if c['selected']:
  entries=json.loads(Path(listing[0]['raw_path']).read_bytes());eligible=sorted([z for z in entries if z['type']=='file' and z['name'].endswith('.conllu')],key=lambda z:z['name']);selected=eligible[0];assert c['selected']=={k:selected[k] for k in ['name','path','type','sha','size']}
 if c['body']:
  body=Path(c['body']['raw_path']).read_bytes();assert len(body)==c['selected']['size']==c['body']['bytes'];assert hashlib.sha256(body).hexdigest()==c['body']['sha256'];assert hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==c['selected']['sha']==c['body']['git_blob_sha'];br=[r for r in receipts if r['tag']==f'case_{i}_chapter'];assert len(br)==1 and br[0]['url']=='https://raw.githubusercontent.com/OliverHellwig/sanskrit/'+folder['commit']+'/'+urllib.parse.quote(c['selected']['path'],safe='/')
assert len(cases)==8 and len(receipts)<=16;exposure=load(o/'exposure_log.json');assert exposure['PRIOR_VAL_body_values']==exposure['PRIOR_FINAL_body_values']==exposure['TRAIN_body_feature_extractions']==exposure['native_values']==0
dump(o/'independent_selection_source_audit.json',dict(status='pass',cases=8,ready=sum(c['body'] is not None for c in cases),requests=len(receipts),all_response_bytes_hashed=bytechecks,first_eligible_chapter_reconstructed=True,Git_blob_and_sha256_verified=True,no_body_text_parsing_or_protected_values=True))
