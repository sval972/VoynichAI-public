from pathlib import Path
import sys,zipfile,email,hashlib,importlib.metadata as im,csv,base64
sys.path.insert(0,str(Path.cwd()))
from packaging.utils import canonicalize_name
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E425_preregistration.json');verify_bindings(P['bindings']);R=Path('results/E425/v1');s=load(R/'producer_summary.json');assert s['status']=='pass';rows=load(R/'raw_wheel_manifest.json');assert len(rows)==len(P['assets'])==58
local=Path(P['environment'])/'Lib/site-packages';installed={canonicalize_name(d.metadata['Name']):d for d in im.distributions(path=[str(local)])};files_checked=0;bytes_checked=0;cache_records=[]
for a,r in zip(P['assets'],rows):
    assert all(r[k]==v for k,v in a.items());q=Path(r['path']);assert q.stat().st_size==r['bytes'] and hashlib.sha256(q.read_bytes()).hexdigest()==a['sha256'];d=installed[a['name']];assert d.version==a['version'] and Path(d.locate_file('')).resolve()==local.resolve()
    with zipfile.ZipFile(q) as wheel:
        names=[n for n in wheel.namelist() if n.endswith('.dist-info/METADATA')];assert len(names)==1;meta=email.message_from_bytes(wheel.read(names[0]));assert canonicalize_name(meta['Name'])==a['name'] and meta['Version']==a['version']
    for line in csv.reader(d.read_text('RECORD').splitlines()):
        name,digest,length=line;path=Path(d.locate_file(name)).resolve();cache_root=(Path.cwd()/'cache/pycache_E425').resolve();generated_cache=path.is_relative_to(cache_root) and path.suffix=='.pyc' and not digest and not length;assert path.is_relative_to(Path(P['environment']).resolve()) or generated_cache,path
        if generated_cache:cache_records.append(path.relative_to(Path.cwd()).as_posix())
        if not digest:continue
        kind,value=digest.split('=',1);assert kind=='sha256';data=path.read_bytes();assert base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip('=')==value and len(data)==int(length);files_checked+=1;bytes_checked+=len(data)
for original in ['logs/E424_base_runtime_metadata_inventory_v1.json','logs/E424_torch_runtime_metadata_inventory_v1.json']:
    for name,old in load(original)['packages'].items():
        if old is None:continue
        matches=[d for d in im.distributions(path=[old['metadata_root']]) if canonicalize_name(d.metadata['Name'])==canonicalize_name(name)];assert len(matches)==1 and matches[0].version==old['version'] and matches[0].requires==old['requires']
stages=load(R/'stages.json');assert [q['name'] for q in stages]==['download_frozen_wheels','offline_install','pip_check','metadata_inventory'] and all(q['returncode']==0 for q in stages)
text=Path(stages[2]['log']).read_text(encoding='utf8');assert 'No broken requirements found.' in text
dump(R/'independent_audit.json',dict(status='pass',predictions={'G1':'PASS','G2':'PASS_METADATA_RECORD_PIP_CHECK','G3':'PASS_INHERITED_METADATA','G4':'PASS'},assets=58,installed_record_files_checked=files_checked,installed_record_bytes_checked=bytes_checked,generated_project_cache_records=cache_records,original_audit_failure_preserved=True,raw_wheel_bytes=sum(r['bytes'] for r in rows),inherited_entire_runtime_file_content_not_freshly_rehashed=True,no_reader_import_model_load_or_inference=True));print(dict(status='pass',assets=58,installed_record_files=files_checked,installed_record_bytes=bytes_checked))
