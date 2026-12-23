"""Close cost scope and admit native only if original complete cost gate passes."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1180_io as io

def main():
    out=io.BASE+'/cost';p=io.load(out+'/complete.json');a=io.load(out+'/audit.json');assert a['audit']=='PASS';assert p['owned_strings_only'] and a['owned_strings_only']
    # Charge producer's manifest creation too: its receipt precedes the output hash
    # manifest. Preserve original timings and add this overhead conservatively.
    extra=max(0.,(R/out/'production_freeze.json').stat().st_mtime-(R/out/'complete.json').stat().st_mtime)
    seconds=dict(producer=p['seconds']+extra+1,auditor=a['seconds']+1);forecasts={k:1.5*(v+30) for k,v in seconds.items()};size=16*1024**2+2*p['new_output_bytes']
    feasible=all(v<=750 for v in forecasts.values()) and size<=128*1024**2
    q=dict(study='E1180',stage='cost',original_phase_seconds=dict(producer=p['seconds'],auditor=a['seconds']),extra_producer_manifest_seconds=extra,additional_receipt_margin_seconds=1,complete_charged_seconds=seconds,forecast_seconds=forecasts,projected_output_bytes=size,feasible=feasible,admission_seconds=750,hard_seconds=900,cap_bytes=128*1024**2,actual_G_likelihoods=0,all_2257_lines_88_groups_and_coefficients_audited=True,no_retiming_or_rescue=True)
    io.write('data/metadata/E1180_cost_qualification.json',q)
    io.write('data/metadata/E1180_cost_exposure_and_closure.json',dict(stage='cost',status='CLOSED',sources=io.load('data/metadata/E1180_cost_registration.json')['sources'],producer=p,auditor=a,new_passes_consumed=2,remaining=0,original_timings_preserved=True))
    if not feasible:print('E1180 PARKED_COST',q,flush=True);return
    old=io.load('data/metadata/E1180_cost_registration.json');paths=set(old['bindings'])|{'tools/prepare_E1180_native.py','data/metadata/E1180_cost_qualification.json','data/metadata/E1180_cost_exposure_and_closure.json',*[f'data/metadata/E1180_native_{v}_history.json' for v in ('extended_model',*io.VIEWS)]}
    fs=io.load(io.BASE+'/source/production_freeze.json')['bindings'];sources={p:fs[p] for p in [io.BASE+'/source/v1/models_extended.json.gz',*[io.BASE+f'/source/v1/{v}/G_records.json.gz' for v in io.VIEWS]]}
    io.write('data/metadata/E1180_native_registration.json',dict(stage='native',sources=sources,passes_per_file=dict(producer=1,auditor=1),bindings={p:io.sha(p) for p in sorted(paths)},cost_qualified=True,source_audit='PASS',source_history='Locally derived E1180 source-stage packet/records from named reused TRAIN inputs; not pristine; original/source/cost scopes CLOSED; no old source/nested binding traversal',status='FROZEN_BEFORE_NEW_DERIVED_NATIVE_BODY_READ',outcome_threshold='both mean>.005/lower>0; opposite both mean<-.005/upper<0; otherwise unresolved',bootstrap_seeds=[1180000,1180001]))
    io.authorize('native');print('E1180 NATIVE READY',q,flush=True)
if __name__=='__main__':main()
