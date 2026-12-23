from pathlib import Path
from urllib.parse import urlsplit
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E420_preregistration.json');verify_bindings(P['bindings']);O=load('data/metadata/E419_preregistration.json');R=Path('results/E420/v1');s=load(R/'producer_summary.json');rows=load(R/'attempts.json');req=load(R/'requests.json');checked=[]
assert len(req)==s['http_requests']<=8 and len(rows)==s['attempts']<=4
for a,o in zip(P['assets'],O['assets']):
    assert {k:v for k,v in a.items() if k!='path'}=={k:v for k,v in o.items() if k!='path'}
    matching=[r for r in rows if r['asset']==a];assert [r['attempt'] for r in matching]==list(range(1,len(matching)+1)) and len(matching)<=2
    for r in matching:
        q=Path(r['path'] if r['status']=='verified' else r['partial_path']);d=q.read_bytes() if q.exists() else b'';h=hashlib.sha256(d).hexdigest();m=hashlib.md5(d).hexdigest();assert len(d)==r.get('bytes',0)
        if 'sha256' in r:assert h==r['sha256'] and m==r['md5']
        if r['status']=='verified':assert len(d)==a['size'] and {'md5':m,'sha256':h}[a['digest_kind']]==a['digest'] and not Path(r['partial_path']).exists()
        else:assert not Path(a['path']).exists() or any(z['status']=='verified' for z in matching)
        checked.append(dict(path=q.as_posix(),exists=q.exists(),bytes=len(d),sha256=h,status=r['status']))
for q in req:
    u=urlsplit(q['url']);assert u.scheme=='https' and u.hostname in ['zenodo.org','files.pythonhosted.org']
assert sum(c['bytes'] for c in checked)==s['total_bytes_written']<=P['total_cap_bytes']
assert len(s['assets_verified'])==sum(r['status']=='verified' for r in rows)
dump(R/'independent_audit.json',dict(status='pass',acquisition_status=s['status'],checked=checked,predictions={'B1':'PASS' if s['status']=='pass' else 'INCOMPLETE','B2':'PASS','B3':'PASS','B4':'PASS'},scope='Exact bytes/source identity and attempt accounting; no runtime certification'))
print(dict(status='pass',acquisition=s['status'],bytes=s['total_bytes_written']))
