from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
P=load('data/metadata/E419_preregistration.json');verify_bindings(P['bindings']);R=Path('results/E419/v1');s=load(R/'producer_summary.json');rec=load(R/'receipts.json');req=load(R/'requests.json')
assert s['status']=='pass' and len(rec)==len(P['assets'])==2 and len(req)==s['http_requests']<=4
checked=[]
for a,r in zip(P['assets'],rec):
    p=Path(a['path']);assert r['asset']==a and r['status']=='verified_raw_bytes' and r['path']==a['path'] and r['http_status']==200
    d=p.read_bytes();h=hashlib.sha256(d).hexdigest();m=hashlib.md5(d).hexdigest();assert len(d)==a['size']==r['bytes'] and h==r['sha256'] and m==r['md5'];assert {'sha256':h,'md5':m}[a['digest_kind']]==a['digest'];assert not p.with_name(p.name+'.partial').exists();checked.append(dict(path=a['path'],bytes=len(d),sha256=h,md5=m))
assert sum(c['bytes'] for c in checked)==s['total_bytes_written']<=P['total_cap_bytes']
model=load('results/LR048/v1/selected_model_metadata.json')['file'];wheel=load('results/LR048/v1/selected_package_metadata.json')['selected_universal_wheel'];assert checked[0]['md5']==model['checksum'].split(':')[1] and checked[1]['sha256']==wheel['digests']['sha256']
dump(R/'independent_audit.json',dict(status='pass',checked=checked,checks={'A1':'PASS','A2':'PASS','A3':'PASS','A4':'PASS'},scope='Exact preserved bytes and frozen-source metadata; no functionality/runtime/inference certification'))
print(dict(status='pass',assets=2,bytes=sum(c['bytes'] for c in checked)))
