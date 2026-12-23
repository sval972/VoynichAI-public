from pathlib import Path
import sys,zipfile,hashlib,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E421_preregistration.json');verify_bindings(P['bindings']);R=Path('results/E421/v1');rows=load(R/'selected_members.json');directory=load(R/'zip_directory.json');s=load(R/'producer_summary.json');assert [r['member'] for r in rows]==P['members']
with zipfile.ZipFile(P['wheel']) as z:
    expected=[dict(name=i.filename,size=i.file_size,compressed_size=i.compress_size,CRC=i.CRC,compression=i.compress_type) for i in z.infolist()];assert directory==expected and len(expected)==s['members_in_directory']
    for r in rows:
        if r['status']=='MISSING':assert r['member'] not in z.namelist();continue
        data=z.read(r['member']);assert data==Path(r['path']).read_bytes() and len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
        if r['member'].endswith('.py'):
            expected=[]
            for n in ast.walk(ast.parse(data.decode('utf8'))):
                if type(n) is ast.Import:expected.append(dict(line=n.lineno,kind='import',names=[a.name for a in n.names]))
                elif type(n) is ast.ImportFrom:expected.append(dict(line=n.lineno,kind='from',module=n.module,level=n.level,names=[a.name for a in n.names]))
            assert sorted(expected,key=lambda x:x['line'])==r['imports']
assert sum(r.get('bytes',0) for r in rows)==s['source_bytes'] and not s['code_executed']
dump(R/'independent_audit.json',dict(status='pass',member_bytes_exact=True,AST_imports_exact=True,predictions={'S1':'PASS','S2':'PENDING_DOCUMENTARY_SYNTHESIS','S3':'PASS','S4':'PASS'},no_runtime_certification=True));print('E421 exact static members independently verified')
