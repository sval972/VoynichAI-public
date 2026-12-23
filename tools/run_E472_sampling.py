from pathlib import Path
from fractions import Fraction
import sys,subprocess,time
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.oriented_sampling import sample_oriented
p=load('data/metadata/E472_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E472/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_oriented_sampling'],capture_output=True,text=True)
(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 8 tests' in q.stderr
y,x=np.indices((128,128));source=np.stack([x,y,x+y],axis=2).astype(np.uint8)
np.save(o/'source.npy',source,allow_pickle=False);rows=[]
for c in p['cases']:
    kwargs={key:[float(Fraction(v)) for v in c[key]] for key in ['origin','along','across']}
    try:
        r=sample_oriented(source,size=p['size'],**kwargs)
        np.savez(o/(c['name']+'.npz'),**r)
        xy=r['source_edge_coordinates']-.5
        exact=np.stack([xy[...,0],xy[...,1],xy.sum(axis=2)],axis=2)
        error=float(np.max(np.abs(exact-r['rgb_float64'])))
        row=dict(name=c['name'],outcome='pass',maximum_analytic_error=error)
        assert error<=p['maximum_error']
    except ValueError as e:
        row=dict(name=c['name'],outcome='refuse',reason=str(e))
    assert row['outcome']==c['expected'];rows.append(row)
dump(o/'summary.json',dict(status='pass',cases=rows,fixtures=8,
                          manual_views=0,native_values=False,body_seconds=time.monotonic()-start))
print(rows)
