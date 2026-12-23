from pathlib import Path
import sys,json,base64,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E509_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E509_output_binding_v1.json')['bindings']);o=Path('results/E509/v1');receipts=load(o/'receipts.json');s=load(o/'selection.json');ref=None;successful=0
for r in receipts:
 if r['status']!='pass_source':continue
 body=Path(r['raw_path']).read_bytes();assert len(body)==r['received_bytes'] and hashlib.sha256(body).hexdigest()==r['sha256'];doc=json.loads(body);successful+=1
 if r['tag']=='ref':ref=doc;assert doc['object']['sha']==s['commit'] and doc['ref']=='refs/heads/master'
 else:assert r['url'].endswith('?ref='+s['commit'])
 if r['tag']=='readme':
  decoded=base64.b64decode(doc['content']);assert decoded==Path(s['readme']['raw_path']).read_bytes() and len(decoded)==doc['size'];assert hashlib.sha1(b'blob '+str(len(decoded)).encode()+b'\0'+decoded).hexdigest()==s['readme']['git_blob_sha']==doc['sha']
 if r['tag']=='files_directory':assert [{k:z[k] for k in ['name','path','type','sha','size']} for z in doc]==s['files'] and len(doc)<1000
assert len(receipts)<=4 and s['corpus_body_reads']==0
dump(o/'independent_metadata_audit.json',dict(status='pass_metadata_preservation',requests=len(receipts),successful_raw_responses=successful,selection_status=s['status'],exact_sha256_and_git_blob_checks=True,pinned_followup_requests=True,no_corpus_body_reads=True,not_context_prior_qualification=True))
