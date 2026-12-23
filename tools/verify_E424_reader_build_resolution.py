from pathlib import Path
from urllib.parse import urlsplit,unquote
from collections import deque
import sys,zipfile,tarfile,hashlib,importlib.metadata as im
sys.path.insert(0,str(Path.cwd()))
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from packaging.version import Version
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E424_preregistration.json');verify_bindings(P['bindings']);F=load('data/metadata/E424_audit_freeze_v1.json');verify_bindings(F['bindings']);R=Path('results/E424/v1');s=load(R/'producer_summary.json');stages=load(R/'stages.json');assert s['status']=='pass' and [q['name'] for q in stages]==['build_coreml','create_overlay','resolve_reader'] and all(q['returncode']==0 for q in stages)
manifest=load(R/'built_wheel_manifest.json');assert len(manifest)==1;path,row=next(iter(manifest.items()));body=Path(path).read_bytes();assert len(body)==row['bytes'] and hashlib.sha256(body).hexdigest()==row['sha256'];copied=0
with zipfile.ZipFile(path) as wheel,tarfile.open('data/raw/E423_dependency_sources/coremltools-8.1.tar.gz','r:gz') as source:
    for name in wheel.namelist():
        if name.endswith('.py'):
            assert wheel.read(name)==source.extractfile('coremltools-8.1/'+name).read();copied+=1
    native_members=[name for name in wheel.namelist() if name.endswith(('.so','.dll','.pyd'))]
shared=load(R/'shared_prerequisite_receipt.json');assert Path(shared['path']).read_text(encoding='utf8').splitlines()==P['shared_read_only_paths']
pool={}
for directory in [str(Path(P['environment'])/'Lib/site-packages')]+P['shared_read_only_paths']:
    for d in im.distributions(path=[directory]):
        key=canonicalize_name(d.metadata['Name'])
        if key not in pool:pool[key]=dict(version=d.version,requires_dist=d.requires or [],metadata_root=str(d.locate_file('')),source='already_available_metadata')
for original in ['logs/E424_base_runtime_metadata_inventory_v1.json','logs/E424_torch_runtime_metadata_inventory_v1.json']:
    for name,old in load(original)['packages'].items():
        if old is None:continue
        matches=[d for d in im.distributions(path=[old['metadata_root']]) if canonicalize_name(d.metadata['Name'])==canonicalize_name(name)]
        assert len(matches)==1 and matches[0].version==old['version'] and matches[0].requires==old['requires']
report=load(R/'pip_resolution_report.json');assert report['environment']['python_full_version']=='3.12.14' and report['environment']['sys_platform']=='win32';new=[]
for item in report['install']:
    meta=item['metadata'];name=canonicalize_name(meta['name']);info=item['download_info'];url=info['url'];u=urlsplit(url);digest=info['archive_info']['hashes']['sha256'];assert len(digest)==64
    if u.scheme=='file':
        q=Path(unquote(u.path).lstrip('/'));assert q.resolve().is_relative_to(Path.cwd().resolve()) and hashlib.sha256(q.read_bytes()).hexdigest()==digest
    else:assert u.scheme=='https' and (u.hostname=='files.pythonhosted.org' or u.hostname in ['download.pytorch.org','download-r2.pytorch.org'])
    pool[name]=dict(version=meta['version'],requires_dist=meta.get('requires_dist',[]),source='resolved_not_installed');new.append(dict(name=name,version=meta['version'],url=url,sha256=digest))
for name,version in [('kraken','6.0.0'),('coremltools','8.1'),('numpy','2.0.2'),('torch','2.6.0+cu124'),('torchvision','0.21.0+cu124')]:assert pool[name]['version']==version
queue=deque((name,()) for name in ['kraken','coremltools','torch','torchvision','numpy']);seen=set();edges=[]
while queue:
    name,extras=queue.popleft()
    if (name,extras) in seen:continue
    seen.add((name,extras));assert name in pool
    for raw in pool[name]['requires_dist']:
        req=Requirement(raw)
        if req.marker and not any(req.marker.evaluate({**report['environment'],'extra':e}) for e in extras or ('',)):continue
        child=canonicalize_name(req.name);assert child in pool,(name,raw)
        assert req.specifier.contains(Version(pool[child]['version']),prereleases=True),(name,raw,pool[child]['version'])
        edges.append(dict(parent=name,requirement=raw,child=child,planned_version=pool[child]['version']));queue.append((child,tuple(sorted(req.extras))))
dump(R/'independent_audit.json',dict(status='pass',predictions={'G1':'PASS','G2':'PASS_PLANNED_GRAPH','G3':'PASS_METADATA_AND_FROZEN_BINDINGS','G4':'PASS'},built_python_members_source_exact=copied,native_library_members=native_members,resolved_artifacts=new,dependency_nodes=len(seen),dependency_edges=edges,inherited_metadata_preserved=True,existing_runtime_entire_file_ledger_not_freshly_rehashed=True,no_model_import_load_or_inference=True))
print(dict(status='pass',source_exact_python_members=copied,resolved_artifacts=len(new),dependency_nodes=len(seen),dependency_edges=len(edges),native_library_members=len(native_members)))
