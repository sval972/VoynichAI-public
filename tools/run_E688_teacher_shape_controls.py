from pathlib import Path
from itertools import product
from collections import Counter
import sys,unittest,gzip,json,time
sys.path.insert(0,str(Path.cwd()))
from src.statistics.carry_copy_shapes import shape_parameters,accepts_shape
from tools.E688_independent_shape import accepted
from tools.E687_independent_copy import decode
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E688_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_carry_copy_shapes.py');assert suite.countTestCases()==22 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();cfg=load('data/metadata/E688_preregistration.json');models=load('results/E687/v1/QUALIFICATION/models.json');roots=[''.join(x) for n in range(1,6) for x in product('ab',repeat=n)];out=Path('results/E688/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);counts=Counter();questions=0;completed=0;start=time.monotonic();stopped=None
with gzip.GzipFile(filename=str(out/'all_teacher_questions.jsonl.gz'),mode='xb',mtime=0) as handle:
    for model in models:
        if Path(cfg['stop_marker']).exists():stopped='STOP_MARKER';break
        if time.monotonic()-start>=cfg['phase_seconds']:stopped='TIME_LIMIT';break
        operators=[k for k,v in model['key'].items() if v is None];assert len(operators)<=1;op=operators[0] if operators else None
        for root in roots:
            for exponent in [2,3,4]:
                p=shape_parameters(root,exponent,op,2)
                for initial in 'ABC':
                    result=decode(root*exponent,model['key'],set(model['eligible']),initial);ok=None
                    if result['status']=='DEFINED':
                        ok=accepts_shape(result['text'],p);assert ok and accepted(result['text'],root,exponent,op,2)
                    counts[result['status']]+=1;questions+=1;handle.write((json.dumps(dict(model_id=model['model_id'],root=root,exponent=exponent,initial=initial,result=result,necessary_shape_accepted=ok),separators=(',',':'))+'\n').encode())
        completed+=1;handle.flush()
        if completed%300==0:print(dict(completed_models=completed,questions=questions),flush=True)
assert stopped or questions==749952;dump(out/'summary.json',dict(status='COMPLETE' if not stopped else 'CENSORED',stop_reason=stopped,models=completed,questions=questions,counts=dict(counts),fixtures=22,seconds=time.monotonic()-start,all_defined_teachers_pass_shape=True));assert sum(p.stat().st_size for p in out.iterdir())<cfg['max_artifact_bytes'];print(load(out/'summary.json'))
