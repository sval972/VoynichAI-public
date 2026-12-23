from pathlib import Path
import sys,subprocess,itertools
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.box_moat_contrast import measure
p=load('data/metadata/E549_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E549/qualification');out.mkdir(parents=True,exist_ok=False)
q=subprocess.run([sys.executable,'-m','unittest','tests.test_box_moat_contrast'],capture_output=True,text=True);(out/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 10 tests' in q.stderr
rows=[]
for bits in itertools.product([0,256],repeat=9):
    a=np.array(bits,dtype=np.int32).reshape(3,3);r=measure(a,[1,1,2,2]);outside=[bits[i] for i in range(9) if i!=4];assert r['core_sum']==bits[4] and r['moat_sum']==sum(outside) and r['moat_minus_core_gray']==(sum(outside)/8-bits[4])/256;rows.append(r)
dump(out/'complete_binary_cases.json',rows);dump(out/'summary.json',dict(status='pass',fixtures=10,complete_binary_cases=512,no_native_pixels=True))
