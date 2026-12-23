"""Activate complete native stage only after independent full cost admission."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1171 import load,write,sha
from tools.run_E1174 import REG,OUT,INPUTS
def main():
    assert not (R/OUT).exists();q=load('results/E1174_cost/qualification.json');assert q['status']=='READY' and q['independent_replay']=='PASS'
    checks=load('data/metadata/E1174_native_scientific_checks.json');assert checks['status']=='PASS'
    old=load('data/metadata/E1174_cost_preregistration.json')['bindings'];paths=list(old)
    paths+=['tools/run_E1174.py','tools/E1174_native_budget.py','tools/prepare_E1174_native.py','tests/test_E1174_native.py','data/metadata/E1174_native_scientific_checks.json','data/metadata/E1174_native_source_review.json','data/metadata/E1174_native_output_accounting.json','results/E1174_cost/qualification.json']
    paths += ['data/metadata/E1174_native_'+name+'_source_history.json' for name in ('models','templates','ZL_frame','IT_frame')]
    freeze=load('results/E1174_preparation/source_fit_output_freeze.json')['bindings']
    write(REG,dict(study='E1174',stage='COMPLETE_NATIVE',sources={p:freeze[p] for p in INPUTS},passes_per_file=dict(producer=1,auditor=1),bindings={p:sha(p) for p in paths},old_original_passes_closed=True,cohorts_per_view_per_model=39,bootstrap_draws_per_view=2000,hard_seconds=900,hard_bytes=128*1024**2,full_protocol_unchanged=True,authority='Continuous eligible TRAIN research authorization; no protected evidence'))
if __name__=='__main__':main()
