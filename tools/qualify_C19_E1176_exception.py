"""Invented-only qualification; creates proposal freeze, never authorization."""
import sys,time,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1176_io as io,C19_E1176_exception as native
from tools.E1176_work import evaluate
from tools.E1176_exact_prior_adapter import engine
from src.statistics.lexical_successor import ALPHABET
OUT='results/C19_E1176_exception_preparation'
PROTOCOL='experiments/PROPOSED_E1176_EXACT_PRIOR_EXCEPTION.md'

def main():
    assert not (R/OUT).exists() and not (R/native.REG).exists() and not (R/native.OUT).exists()
    checks=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','tests.test_lexical_successor','tests.test_E1176_exact_prior','-v'],capture_output=True,text=True,encoding='utf8')
    log='logs/research_run_20261026/C19_E1176_exception_checks.txt';(R/log).write_text(checks.stdout+checks.stderr,encoding='utf8');assert checks.returncode==0,checks.stderr
    data=io.readgz('results/E1176_v2_preparation/owned_inputs.json.gz')
    for models in data['bundle'].values():
        for model in models:model['prior_A']='3/5' if model['prior_A']==.6 else '2/5'
    io.write(f'{OUT}/owned_inputs.json.gz',data,True);timings={};sizes={}
    for phase,is_audit in [('producer',False),('auditor',True)]:
        start=time.monotonic();active=None
        def budget():assert time.monotonic()-start<900 and sum(p.stat().st_size for p in (R/OUT).rglob('*') if p.is_file())<128*1024**2
        def output(path,x):
            io.near(x,io.readgz(f'results/E1176_v2_preparation/{phase}/{path}'),'unchanged_v2.'+path)
            if is_audit:io.near(x,io.readgz(f'{OUT}/producer/{path}'),path)
            io.write(f'{OUT}/{phase}/{path}',x,True);budget()
        def progress(x):
            nonlocal active
            active=x
        try:
            output('source_support.json.gz',{v:io.validate_frame(rows,data['split'],data['folds'],ALPHABET) for v,rows in data['frames'].items()})
            summary=evaluate(data['frames'],data['bundle'],data['fit_groups'],engine(is_audit),output,budget,progress)
            assert len(summary['configurations'])==2
            output('summary.json.gz',summary);timings[phase]=time.monotonic()-start;sizes[phase]=sum(p.stat().st_size for p in (R/OUT/phase).rglob('*') if p.is_file())
            io.write(f'{OUT}/{phase}_complete.json',dict(seconds=timings[phase],owned_only=True,all_v2_outputs_unchanged=True));print(phase,timings[phase],flush=True)
        except BaseException as ex:
            if active:io.write(f'{OUT}/{phase}_original_active_partial.json.gz',active,True)
            io.write(f'{OUT}/{phase}_original_failure.json',dict(type=type(ex).__name__,message=str(ex),original_partial=True));raise
    forecast={phase:1.5*(seconds+30) for phase,seconds in timings.items()};projected=2*max(sizes.values())+16*1024**2
    qualification=dict(owned_only=True,scientific_checks=13,all_v2_owned_outputs_unchanged=True,phase_seconds=timings,forecast_seconds=forecast,projected_output_bytes=projected,new_native_passes=0,feasible=all(x<=750 for x in forecast.values()) and projected<=128*1024**2)
    io.write('data/metadata/C19_E1176_exception_qualification.json',qualification)
    assert qualification['feasible'],'Park without another qualification attempt'
    original=io.load('data/metadata/E1176_v2_preregistration.json');bindings=original['bindings'].copy()
    for path in [PROTOCOL,'tools/E1176_exact_prior_adapter.py','tools/C19_E1176_exception.py','tools/qualify_C19_E1176_exception.py','tests/test_E1176_exact_prior.py',log,'data/metadata/C19_E1176_exception_qualification.json','results/E1176_v2/closure.json','data/metadata/C19_E1176_exception_model_history.json','data/metadata/C19_E1176_exception_ZL_history.json','data/metadata/C19_E1176_exception_IT_history.json']:
        bindings[path]=io.sha(path)
    io.write(native.REG,dict(scope=native.SCOPE,status='PROPOSAL_ONLY_ACTUAL_HUMAN_GRANT_REQUIRED',protocol_sha256=io.sha(PROTOCOL),sources=io.SOURCES,passes_per_file=dict(producer=1,auditor=1),fit_groups=original['fit_groups'],bindings=bindings,qualification=qualification,old_passes_closed=True,source_history='Known E1176 failed source exposure; original3 consumed3unused retired; no pristine claim'))
    print('PROPOSAL QUALIFIED; NATIVE REFUSES WITHOUT EXACT GRANT',flush=True)
if __name__=='__main__':main()
