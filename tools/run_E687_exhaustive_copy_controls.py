from pathlib import Path
from collections import Counter
from itertools import product
from datetime import datetime,timezone
import sys,unittest,time,gzip,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from src.statistics.reset_copy_reader import decode_copy
from tools.E687_independent_copy import decode
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E687_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_reset_copy_reader.py');assert suite.countTestCases()==22 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();cfg=load('data/metadata/E687_preregistration.json');out=Path('results/E687/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);chunks=[''.join(x) for n in [1,2] for x in product('ABC',repeat=n)];maps=[dict(zip('ab',v,strict=True)) for v in product(chunks,repeat=2)]+[{'a':None,'b':v} for v in chunks]+[{'a':v,'b':None} for v in chunks];sets=[{c for c,on in zip('ABC',flags,strict=True) if on} for flags in product([False,True],repeat=3)];roots=[''.join(x) for n in range(1,6) for x in product('ab',repeat=n)];models=[];counts=Counter();questions=0;start=time.monotonic();stopped=None
with gzip.GzipFile(filename=str(out/'all_control_questions.jsonl.gz'),mode='xb',mtime=0) as handle:
    for key in maps:
        for eligible in sets:
            if Path(cfg['stop_marker']).exists():stopped='STOP_MARKER';break
            if time.monotonic()-start>=cfg['phase_seconds']:stopped='TIME_LIMIT';break
            mid=len(models);models.append(dict(model_id=mid,key=key,eligible=sorted(eligible)))
            for root in roots:
                base=decode_copy(root,key,eligible);assert base==decode(root,key,eligible)
                for exponent in [2,3,4]:
                    units=root*exponent;result=decode_copy(units,key,eligible);assert result==decode(units,key,eligible);counts[result['status']]+=1
                    if base['status']=='DEFINED':assert result['status']=='DEFINED' and result['text']==base['text']*exponent and result['final_memory']==base['final_memory'] and len(units)<=len(result['text'])<=2*len(units)
                    else:assert result['status']=='UNDEFINED_COPY_CONTEXT' and result['failed_position']==base['failed_position']
                    handle.write((json.dumps(dict(model_id=mid,root=root,exponent=exponent,base_result=base,result=result),separators=(',',':'))+'\n').encode());questions+=1
            handle.flush()
        if stopped:break
    if not stopped:assert len(models)==1344 and questions==249984
dump(out/'models.json',models);dump(out/'summary.json',dict(status='COMPLETE' if not stopped else 'CENSORED',stop_reason=stopped,models=len(models),questions=questions,counts=dict(counts),fixtures=22,seconds=time.monotonic()-start,all_defined_reset_powers_preserved=True,independent_nearest_literal_oracle_agrees=True));assert sum(p.stat().st_size for p in out.iterdir())<cfg['max_artifact_bytes'];print(load(out/'summary.json'))
