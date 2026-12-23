"""One actual-parameter/invented-string cost run per phase; no query frames."""
import sys,time,json,gzip,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1171 import load,write,sha,readgz
from tools.E1174_io import code_check
from src.statistics import random_row_evaluation as e
from tools.E1174_io import compile_base
REG='data/metadata/E1174_cost_preregistration.json';OUT='results/E1174_cost'
MODEL='results/E1174_preparation/TRAIN_models.json.gz'
TEMPLATE='results/E1174_preparation/generator_templates.json'
OFFSET=900000000

def main(audit=False):
    start=time.monotonic();phase='auditor' if audit else 'producer';reg=load(REG);code_check(reg['bindings'])
    assert reg['stage']=='ACTUAL_PARAMETERS_SYNTHETIC_COST' and set(reg['sources'])=={MODEL,TEMPLATE} and reg['passes_per_file']==dict(producer=1,auditor=1)
    write(f'{OUT}/{phase}_started.json',dict(stage=reg['stage'],sources=reg['sources'],one_pass_reserved_each=True,synthetic_strings_only=True,native_frames_not_permitted=True,unused_slots_retired_on_failure=True))
    def budget():
        assert time.monotonic()-start<900,'Frozen qualification hard900s cap'
        assert sum(p.stat().st_size for p in (R/OUT).rglob('*') if p.is_file())<128*1024**2,'Frozen storage cap'
    def output(p,packet):
        write(f'{OUT}/{phase}/{p}',packet,True);budget()
    seen=set()
    def read(p):
        if p not in reg['sources'] or p in seen:raise PermissionError('No unlisted/repeated qualification input pass')
        seen.add(p)
        b=(R/p).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==reg['sources'][p]
        raw=gzip.decompress(b) if p.endswith('.gz') else b;assert len(raw)<=64*1024**2;return json.loads(raw)
    try:
        models=read(MODEL);templates=read(TEMPLATE);assert models['parameter_only'] and not templates['query_K_glyphs_firstword_or_strings_present'];views=('ZL_EVA','IT_EVA');bb={}
        t=time.monotonic()
        for view in views:
            bb[view]=e.bases(models['views'][view],audit)
            for fold,base in bb[view].items():
                assert compile_base(base)=={k:models['views'][view][str(fold)][k] for k in ('snapshot','first_probabilities','first_cdf','first_denominator','rows')};budget()
        build=time.monotonic()-t;generation=0.;density=0.;synthetic={};generated_bytes=0;density_bytes=0
        for vi,view in enumerate(views):
            for rep in range(2):
                for mode in ('GLOBAL','GROUP'):
                    t=time.monotonic()
                    def savefold(packet):output(f'{view}/{mode}/{rep}/fold_{packet["state"]["fold"]}.json.gz',packet)
                    result=e.generate(templates['views'][view],models['views'][view],vi,rep,mode,audit,budget,OFFSET,bb[view],savefold)
                    feature=e.stats(result['records'],audit);output(f'{view}/{mode}/{rep}/features.json.gz',feature)
                    generation+=time.monotonic()-t
                    if mode=='GLOBAL' and rep==0:synthetic[view]=result['records']
                    print(phase,'synthetic',view,mode,rep,'seconds',round(time.monotonic()-start,2),flush=True)
            t=time.monotonic()
            def checkpoint(kind,packet):
                ix=packet['fold'] if kind=='fold' else packet['first_rep'];output(f'{view}/density_checkpoints/{kind}_{ix}.json.gz',packet)
            result=e.score_view(synthetic[view],models['views'][view],11740000+vi,audit,2000,budget,checkpoint)
            output(f'{view}/invented_density.json.gz',result);density+=time.monotonic()-t
            print(phase,view,'invented full density and2000 resamples complete',round(time.monotonic()-start,2),flush=True)
        basepath=R/OUT/phase
        generated_bytes=sum(p.stat().st_size for v in views for m in ('GLOBAL','GROUP') for p in (basepath/v/m).rglob('*') if p.is_file())
        density_bytes=sum(p.stat().st_size for v in views for p in (basepath/v).rglob('*') if p.is_file())-generated_bytes
        forecast=1.5*(build+density+generation*39/2+30);bytes_forecast=int(2*(generated_bytes*39/2+density_bytes)+2*1024**2)
        receipt=dict(phase=phase,build_seconds=build,density_bootstrap_seconds=density,sampling_seconds=generation,forecast_seconds=forecast,projected_complete_bytes=bytes_forecast,passes=forecast<=750 and bytes_forecast<=128*1024**2,seconds=time.monotonic()-start,synthetic_seed_offset=OFFSET,actual_query_effects_computed=False,native_cohorts_generated=0,all_synthetic_draws_preserved=True)
        write(f'{OUT}/{phase}_complete.json',receipt)
        if audit:
            a=R/OUT/'producer';b=R/OUT/'auditor';pa=sorted(p.relative_to(a).as_posix() for p in a.rglob('*.gz'));pb=sorted(p.relative_to(b).as_posix() for p in b.rglob('*.gz'));assert pa==pb
            for p in pa:e.near(readgz(f'{OUT}/producer/{p}'),readgz(f'{OUT}/auditor/{p}'),p)
            producer=load(f'{OUT}/producer_complete.json');write(f'{OUT}/qualification.json',dict(status='READY' if producer['passes'] and receipt['passes'] else 'PARKED_COST',independent_replay='PASS',producer=producer,auditor=receipt,native_query_effects_computed=False))
        budget();print('E1174',phase,'cost',receipt,flush=True)
    except BaseException as ex:
        write(f'{OUT}/{phase}_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,original_partial=True,no_rerun_or_native_pilot=True));raise
if __name__=='__main__':main(audit='--audit' in sys.argv)
