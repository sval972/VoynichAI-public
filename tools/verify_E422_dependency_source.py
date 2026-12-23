from pathlib import Path
import sys,zipfile,hashlib,json,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E422_preregistration.json');verify_bindings(P['bindings']);R=Path('results/E422/v1');rows=load(R/'selected_members.json');receipt=load(R/'metadata_receipt.json');s=load(R/'producer_summary.json');assert [z['member'] for z in rows]==P['members']
with zipfile.ZipFile(P['wheel']) as archive:
    for r in rows:
        data=archive.read(r['member']);assert data==Path(r['path']).read_bytes() and len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
        if r['member'].endswith('.py'):
            imports=[]
            for n in ast.walk(ast.parse(data.decode('utf8'))):
                if isinstance(n,ast.Import):imports.append(dict(line=n.lineno,kind='import',names=[a.name for a in n.names]))
                elif isinstance(n,ast.ImportFrom):imports.append(dict(line=n.lineno,kind='from',module=n.module,level=n.level,names=[a.name for a in n.names]))
            assert sorted(imports,key=lambda z:z['line'])==r['imports']
body=Path(receipt['path']).read_bytes();assert len(body)==receipt['bytes'] and hashlib.sha256(body).hexdigest()==receipt['sha256'] and receipt['requests']==1 and receipt['url']==P['endpoint']
if receipt['json_parsed']:
    obj=json.loads(body);m=load(R/'coremltools_selected_metadata.json');assert m==dict(name=obj['info']['name'],version=obj['info']['version'],requires_python=obj['info']['requires_python'],requires_dist=obj['info']['requires_dist'],license=obj['info']['license'],release_artifacts=obj['urls']) and m['version']=='8.1'
assert len(rows)==s['source_members'] and sum(r['bytes'] for r in rows)==s['source_bytes']
dump(R/'independent_audit.json',dict(status='pass',source_members=len(rows),metadata_status=s['metadata_status'],predictions={'D1':'PASS','D2':'PENDING_STATIC_SYNTHESIS','D3':s['metadata_status'],'D4':'PASS'},no_runtime_certification=True));print(dict(status='pass',source_members=len(rows),metadata_status=s['metadata_status']))
