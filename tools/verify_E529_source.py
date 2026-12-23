from pathlib import Path,PurePosixPath
import sys,hashlib,base64,tarfile
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E529_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E529_output_binding_v1.json')['bindings']);o=Path('results/E529/v1');inventory=load(o/'source_file_inventory.json');selected=load(o/'frozen_selected_source_paths.json');raw=Path('data/raw/E529_Archetype_source');tags=load(raw/'tags.json');expected_tag=next((name for name in ['refs/tags/2.7','refs/tags/v2.7'] if any(r['ref']==name for r in tags)),None);assert selected['selected_ref']==(expected_tag or 'refs/heads/master');commit=load(raw/'commit.json');tree=load(raw/'tree.json');assert commit['sha']==selected['commit']==inventory['commit'] and tree['sha']==commit['tree']['sha']==selected['tree_sha'] and not tree['truncated'];blobs=[r for r in tree['tree'] if r['type']=='blob'];expected=[r for r in blobs if r['path']=='digipal/models.py' and r.get('size',0)<=1048576]+sorted([r for r in blobs if r['path'].endswith('.js') and 'annotat' in PurePosixPath(r['path']).name and not any(x in PurePosixPath(r['path']).parts for x in ['vendor','node_modules']) and r.get('size',0)<=1048576],key=lambda r:r['path'])[:3];assert selected['files']==expected
for i,r in enumerate(inventory['files']):
 assert r['selection']==expected[i]
 if r['status']!='READY_SOURCE_ONLY':continue
 body=Path(r['raw_path']).read_bytes();metadata=load(raw/f'file_{i}_contents.json');assert base64.b64decode(metadata['content'])==body and len(body)==r['bytes']==r['selection']['size'] and sha(r['raw_path'])==r['sha256'] and hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==r['selection']['sha']
with tarfile.open('data/raw/E526_annotation_package/project.tar.gz','r:gz') as archive:
 f=archive.extractfile('digipal_project/settings.py')
 with f:body=f.read(2049)
assert len(body)==77 and body==Path(inventory['settings']['raw_path']).read_bytes()
for r in load(o/'receipts.json'):
 path=r.get('raw_path',r['partial_path']);h=r.get('sha256',r.get('partial_sha256'))
 if h is not None:assert sha(path)==h
dump(o/'independent_source_identity_audit.json',dict(status='pass',commit=selected['commit'],selected_files=len(expected),source_Git_blobs_and_bytes_checked=True,settings_bytes_checked=77,exact_runtime_identity_unestablished=True,no_code_execution_or_native_pixels=True))
