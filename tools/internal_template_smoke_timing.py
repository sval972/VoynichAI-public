"""Separate import latency from invented actual forecast/generation cost."""
from pathlib import Path
import importlib.util
import json
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
started=time.perf_counter()
from tools import internal_template_study as study
spec=importlib.util.spec_from_file_location('owned_template_fixture',ROOT/'tests/test_internal_template_study.py')
fixture=importlib.util.module_from_spec(spec);spec.loader.exec_module(fixture)
imports=time.perf_counter()-started
print('IMPORT_COMPLETE',imports,flush=True)
results={}
for audit in (False,True):
    records,fit=fixture.fixture(audit)
    point=time.perf_counter();words=study.forecast(records,fit,audit,lambda:None)
    results[str(audit)]={'forecast_words':len(words),'forecast_seconds':time.perf_counter()-point,'generation':{}}
    for mode in study.MODELS[:3]:
        point=time.perf_counter();text=study.draw(study.schedule(records),fit,mode,19,audit,lambda:None)
        results[str(audit)]['generation'][mode]={'words':sum(len(t.split(' ')) for t in text),
            'seconds':time.perf_counter()-point}
        print(audit,mode,results[str(audit)]['generation'][mode],flush=True)
result=dict(status='PASS',native_source_file_admissions=0,invented_only=True,import_seconds=imports,
            phases=results,seconds=time.perf_counter()-started,not_full_pipeline_cost_certificate=True)
with (ROOT/'results/preparation/20261121_internal_template/smoke_timing.json').open('x',encoding='utf8') as f:
    json.dump(result,f,indent=2);f.write('\n')
