"""Freeze invented-string cost before any qualification input passes."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1171 import load,write,sha
from tools.qualify_E1174 import MODEL,TEMPLATE,REG,OUT
def main():
    assert not (R/OUT).exists();assert load('results/E1174_preparation/source_fit_audit.json')['audit']=='PASS'
    old=load('data/metadata/E1174_stage1_preregistration.json')['bindings'];paths=[p for p in old if not p.startswith('results/')]
    paths+=['tools/qualify_E1174.py','tools/prepare_E1174_cost.py','data/metadata/E1174_cost_scientific_checks.json','results/E1174_preparation/source_fit_audit.json','results/E1174_preparation/source_fit_complete.json','results/E1174_preparation/source_fit_output_freeze.json']
    freeze=load('results/E1174_preparation/source_fit_output_freeze.json')['bindings']
    write(REG,dict(study='E1174',stage='ACTUAL_PARAMETERS_SYNTHETIC_COST',sources={p:freeze[p] for p in (MODEL,TEMPLATE)},passes_per_file=dict(producer=1,auditor=1),bindings={p:sha(p) for p in paths},original_sources_closed_six_passes_consumed=True,native_frames_forbidden=True,forecast_limit_seconds=750,hard_seconds=900,hard_bytes=128*1024**2,seed_offset=900000000,no_requalification_or_cost_rescue=True))
if __name__=='__main__':main()
