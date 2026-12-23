from pathlib import Path
import sys,re,html,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E399_metadata_parser import parse
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E399_preregistration.json');verify_bindings(reg['bindings'])
receipt=load('results/E399/v1/metadata_receipts.json');a,b=receipt['receipts'];assert receipt['requests']==2 and receipt['redirects_followed']==0
for r in [a,b]:assert sha(r['body_path'])==r['sha256'] and Path(r['body_path']).stat().st_size==r['body_bytes'] and r['within_body_cap'] and r['error'] is None
assert a['status']==307 and b['status']==200
url='https://huggingface.co/datasets/CATMuS/medieval/resolve/main/train/'+reg['source_file']
s=Path(b['body_path']).read_text(encoding='utf8');parsed=parse(s,url,a['public_headers']['X-Repo-Commit'])
# Independent direct source-string assertions validate retained selected values.
u=html.unescape(s);rev=a['public_headers']['X-Repo-Commit'];assert parsed['values']['revision']==rev and len(re.findall('"name":"main","ref":"refs/heads/main","targetCommit":"'+rev+'"',u))==1
assert '"fileSize":'+str(parsed['values']['bytes']) in u and '"downloadUrl":"'+url+'"' in u and '"requireAuth":false' in u
dump(Path('results/E399/v1/metadata_validation.json'),dict(status='pass',parsed=parsed,source_bytes_and_header_revision_verified=True,parser_designed_after_metadata_inspection=True,not_blind_discovery=True,dataset_downloads=0,label_reads=0,image_views=0,parquet_column_access_documentation='UNKNOWN_RETURNED_BODY_TRUNCATED',package_candidate='pyarrow==20.0.0',package_not_installed=True))
print(dict(status='pass',values=parsed['values'],file_content_hash=parsed['file_content_hash']))
