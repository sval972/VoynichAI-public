from pathlib import Path
import sys,tarfile,hashlib,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E423_preregistration.json');verify_bindings(P['bindings']);a=P['asset'];R=Path('results/E423/v1');d=Path(a['path']).read_bytes();assert len(d)==a['size'] and hashlib.sha256(d).hexdigest()==a['digest'];rec=load(R/'download_receipt.json');assert rec['sha256']==a['digest'] and rec['bytes']==a['size'] and rec['requests']==1 and rec['http_status']==200
rows=load(R/'selected_members.json');assert [r['member'] for r in rows]==P['members']
with tarfile.open(a['path'],'r:gz') as archive:
    expected=[dict(name=m.name,size=m.size,type='file' if m.isfile() else 'directory') for m in archive.getmembers()];assert expected==load(R/'tar_directory.json')
    for r in rows:
        if r['status']=='MISSING':assert r['member'] not in archive.getnames();continue
        body=archive.extractfile(r['member']).read();assert body==Path(r['path']).read_bytes() and len(body)==r['bytes'] and hashlib.sha256(body).hexdigest()==r['sha256']
        if r['member'].endswith('.py'):
            imp=[]
            for n in ast.walk(ast.parse(body.decode('utf8'))):
                if isinstance(n,ast.Import):imp.append(dict(line=n.lineno,kind='import',names=[x.name for x in n.names]))
                elif isinstance(n,ast.ImportFrom):imp.append(dict(line=n.lineno,kind='from',module=n.module,level=n.level,names=[x.name for x in n.names]))
            assert sorted(imp,key=lambda z:z['line'])==r['imports']
dump(R/'independent_audit.json',dict(status='pass',source_digest=a['digest'],member_bytes_and_AST_exact=True,predictions={'C1':'PASS','C2':'PENDING_STATIC_SYNTHESIS','C3':'PASS','C4':'PASS'},no_runtime_certification=True));print('E423 exact source archive independently audited')
