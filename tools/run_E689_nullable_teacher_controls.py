from pathlib import Path
from itertools import product
from collections import Counter
import sys,unittest,time,gzip,json
sys.path.insert(0,str(Path.cwd()))
from src.statistics.nullable_copy_shapes import decode_nullable,nullable_parameters,nullable_accepts
from tools.E689_independent_nullable import decode,accepted
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E689_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_nullable_copy_shapes.py');assert suite.countTestCases()==24 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();cfg=load('data/metadata/E689_preregistration.json');out=Path('results/E689/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);roots=[''.join(x) for n in range(1,5) for x in product('abc',repeat=n)];eligible_sets=[[c for c,on in zip('ABC',flags,strict=True) if on] for flags in product([False,True],repeat=3)];models=[];counts=Counter();empty=questions=0;start=time.monotonic();stop=None
with gzip.GzipFile(filename=str(out/'all_teacher_questions.jsonl.gz'),mode='xb',mtime=0) as handle:
    for values in product(['',None,'A','B','AB'],repeat=3):
        for eligible in eligible_sets:
            if Path(cfg['stop_marker']).exists():stop='STOP_MARKER';break
            if time.monotonic()-start>=cfg['phase_seconds']:stop='TIME_LIMIT';break
            key=dict(zip('abc',values,strict=True));roles={u:('COPY' if v is None else 'NULL' if v=='' else 'LITERAL') for u,v in key.items()};mid=len(models);models.append(dict(model_id=mid,key=key,roles=roles,eligible=eligible))
            for root in roots:
                for e in [2,3,4]:
                    p=nullable_parameters(root,e,roles,2)
                    for initial in 'ABC':
                        r=decode_nullable(root*e,key,set(eligible),initial);assert r==decode(root*e,key,set(eligible),initial);ok=None
                        if r['status']=='DEFINED':ok=nullable_accepts(r['text'],p);assert ok and accepted(r['text'],root,e,roles,2);empty+=r['text']==''
                        counts[r['status']]+=1;questions+=1;handle.write((json.dumps(dict(model_id=mid,root=root,exponent=e,initial=initial,result=r,necessary_shape_accepted=ok),separators=(',',':'))+'\n').encode())
            handle.flush()
            if len(models)%200==0:print(dict(models=len(models),questions=questions),flush=True)
        if stop:break
assert stop or questions==1080000;dump(out/'models.json',models);dump(out/'summary.json',dict(status='COMPLETE' if not stop else 'CENSORED',stop_reason=stop,models=len(models),questions=questions,counts=dict(counts),defined_empty_outputs=empty,fixtures=24,seconds=time.monotonic()-start,all_defined_teachers_obey_shape=True));assert sum(p.stat().st_size for p in out.iterdir())<cfg['max_artifact_bytes'];print(load(out/'summary.json'))
