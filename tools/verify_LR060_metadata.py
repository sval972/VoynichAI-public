from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR060_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/LR060_output_binding_v1.json')['bindings']);o=Path('results/LR060');receipts=load(o/'receipts.json');assert len(receipts)==2
for r in receipts:assert r['status']=='pass_source' and sha(r['raw_path'])==r['sha256']
record=load('literature/raw/LR060/zenodo_record_18827108.json');saved=load(o/'source_metadata.json');assert record['id']==saved['record_id']==18827108 and record['metadata']==saved['metadata'] and record['files']==saved['file_manifest'];readme=next(f for f in record['files'] if f['key']=='README.md');body=Path('literature/raw/LR060/README.md').read_bytes();assert len(body)==readme['size'] and readme['checksum']=='md5:'+hashlib.md5(body).hexdigest();assert [p.name for p in Path('literature/raw/LR060').iterdir()]==['zenodo_record_18827108.json','README.md'] or set(p.name for p in Path('literature/raw/LR060').iterdir())=={'zenodo_record_18827108.json','README.md'}
dump(o/'independent_metadata_audit.json',dict(status='pass',responses_checked=2,README_bytes=len(body),published_MD5_and_SHA256_checked=True,no_archive_or_native_values_opened=True,not_annotation_ground_truth=True))
