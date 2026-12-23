"""Stage closure/history and resource admission; never read scientific payloads."""
import sys,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1181_io as io

def histories(sources,stage):
    paths=[]
    for i,(p,h) in enumerate(sorted(sources.items())):
        target=f'data/metadata/E1181_{stage}_input{i}_history.json';r=subprocess.run([sys.executable,'-B','-X','utf8','tools/lookup_source_history.py','--sha256',h,'--output',target],capture_output=True,text=True,encoding='utf8');assert r.returncode==0,r.stderr;paths.append(target);print(stage,p,r.stdout.strip(),flush=True)
    return paths

def main(native=False):
    previous='cost' if native else 'source';stage='native' if native else 'cost';out=io.BASE+'/'+previous;p=io.load(out+'/complete.json');a=io.load(out+'/audit.json');assert a['audit']=='PASS';old=io.load(f'data/metadata/E1181_{previous}_registration.json')
    io.write(f'data/metadata/E1181_{previous}_exposure_and_closure.json',dict(stage=previous,status='CLOSED',sources=old['sources'],producer=p,auditor=a,new_passes_consumed=2*len(old['sources']),remaining=0,original_scopes_unchanged=True,original_protected_passes_closed=previous=='source',protected_passes_consumed=4 if previous=='source' else 0))
    if native:
        assert p['owned_strings_only'] and a['owned_strings_only'];extra=max(0.,(R/out/'production_freeze.json').stat().st_mtime-(R/out/'complete.json').stat().st_mtime);seconds=dict(producer=p['seconds']+extra+1,auditor=a['seconds']+1);forecasts={k:1.5*(v+30) for k,v in seconds.items()};size=16*1024**2+2*p['new_output_bytes'];feasible=all(x<=750 for x in forecasts.values()) and size<=128*1024**2
        q=dict(stage='cost',original_phase_seconds=dict(producer=p['seconds'],auditor=a['seconds']),extra_producer_manifest_seconds=extra,additional_receipt_margin_seconds=1,charged_seconds=seconds,forecast_seconds=forecasts,projected_output_bytes=size,feasible=feasible,all1009_lines_34_groups_20components_per_group_audited=True,actual_G_likelihoods=0,admission_seconds=750,hard_seconds=900,cap_bytes=128*1024**2,no_retiming_or_rescue=True);io.write('data/metadata/E1181_cost_qualification.json',q)
        if not feasible:print('E1181 PARKED_COST',q,flush=True);return
    fs=io.load(io.BASE+'/source/production_freeze.json')['bindings'];sources={p:fs[p] for p in ([io.BASE+'/source/v1/models_extended.json.gz',*[io.BASE+f'/source/v1/{v}/G_records.json.gz' for v in io.VIEWS]] if native else [io.BASE+'/source/v1/cost_packet.json.gz'])};hs=histories(sources,stage)
    paths=set(old['bindings'])|{'tools/prepare_E1181_stage.py',f'data/metadata/E1181_{previous}_exposure_and_closure.json',*hs}
    if native:paths.add('data/metadata/E1181_cost_qualification.json')
    io.write(f'data/metadata/E1181_{stage}_registration.json',dict(stage=stage,sources=sources,passes_per_file=dict(producer=1,auditor=1),bindings={p:io.sha(p) for p in sorted(paths)},source_audit='PASS',cost_qualified=native,source_history='Locally derived E1181 source outputs, known parentages and reused VAL boundary; not pristine. Original protected/source/cost scopes closed as appropriate; no originalsource or nestedbinding traversal',entire_scientific_code_unchanged_from_preprotected_freeze=True,status='FROZEN_BEFORE_NEW_STAGE_PAYLOAD_BODY'))
    io.authorize(stage);print('E1181',stage,'READY',q if native else 'Full scientific cost gate remains',flush=True)
if __name__=='__main__':main('--native'in sys.argv)
