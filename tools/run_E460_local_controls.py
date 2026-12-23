from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.local_context_execution import execute
p=load('data/metadata/E460_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E460/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_local_context_agreement','tests.test_image_patch_agreement'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr;rows=[]
for name in p['cases']:
    spec=load('results/E457/v1/'+name+'/case_input.json')
    for i,box in enumerate(p['boxes']):
        assert time.monotonic()-start<300;key=name+'_context'+str(i);m=execute(spec,box,o/key);met=(m['status']=='SUPPORTED_LOCAL_IMAGE_AGREEMENT')==spec['positive'];rows.append(dict(case=key,positive=spec['positive'],prediction_met=met,**m));print(rows[-1],flush=True)
dump(o/'summary.json',dict(status='pass_execution',joint_registered_control_readiness=all(r['prediction_met'] for r in rows),cases=16,positive_contexts=6,negative_contexts=10,rows=rows,body_seconds=time.monotonic()-start,native_values_or_views=0));print(load(o/'summary.json')['joint_registered_control_readiness'])
