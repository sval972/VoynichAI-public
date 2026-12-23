"""First frozen-prefix GLYPHchoice transfer forecast; no target parameter updates."""
import sys,time,math,unittest
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1138_io import load,sha,verify,inputs,identity,fold,VIEWS,save
from src.statistics.eligible_line import FrozenRows
from src.statistics.prefix_glyph_transfer import score,summarize,decision

def main():
    start=time.monotonic();reg=load('data/metadata/E1138_preregistration.json');verify(reg);tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_prefix_glyph_transfer.py'));assert tests.wasSuccessful()
    paths=['src/statistics/prefix_glyph_transfer.py','src/statistics/eligible_line.py','tools/E1138_io.py','tools/run_E1138.py','tools/audit_E1138.py','tests/test_prefix_glyph_transfer.py']
    save('data/metadata/E1138_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1138/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;completed=0;events=0;active=None;maxfull=0.
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap'
    write('results/E1138/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),provided_prefix_words=2,alpha=20,only_glyphchoice_update=True,counts_frozen_before_suffix=True,proper_complete_suffix=True,complete_full_line=False))
    try:
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1138/v1/{view}';(R/folder).mkdir();rows=inputs(view);groups=defaultdict(list)
            for f in range(5):
                snapshot,target=fold(view,f,rows);law=FrozenRows(snapshot);ff=f'{folder}/fold{f}';(R/ff).mkdir()
                for r,old,bindings in target:
                    active=dict(configuration=view,**identity(r),bindings=bindings);x=score(law,r['original_line']);d=abs(x['GLOBAL_prefix_log_probability']+x['GLOBAL_suffix_log_probability']-old);maxfull=max(maxfull,d);assert d<=1e-9
                    record=dict(**identity(r),bindings=bindings,original_full_log_probability=old,full_prefix_suffix_residual=d,**x);write(f'{ff}/prediction_{r["source_index"]}.json.gz',record,True);groups[r['group']].append(record);completed+=1;events+=len(x['events']);active=None
                    if completed%25==0:budget()
                print(view,f,'prefix-only forecasts saved',completed,round(time.monotonic()-start,2),flush=True)
            gs=[]
            for g,rs in sorted(groups.items()):
                n=sum(r['suffix_glyphs'] for r in rs);assert n>0;a=math.fsum(r['GLOBAL_suffix_log_probability'] for r in rs);b=math.fsum(r['PREFIX_GLYPH_suffix_log_probability'] for r in rs);gain=math.fsum(r['gain_nats'] for r in rs)/math.log(2);assert abs((b-a)/math.log(2)-gain)<=1e-8;z=dict(group=g,fold=rs[0]['fold'],lines=len(rs),suffix_glyphs=n,GLOBAL_log_probability=a,PREFIX_GLYPH_log_probability=b,gain_bits=gain,gain_bits_per_suffix_glyph=gain/n,source_indices=[r['source_index'] for r in rs]);write(f'{folder}/group_{g}.json',z);gs.append(z)
            bs=summarize(gs,1138000+vi);write(f'{folder}/bootstrap.json',bs);z=dict(configuration=view,summary=bs['summary'],groups=len(gs),lines=len(rows),suffix_glyphs=sum(g['suffix_glyphs'] for g in gs));write(f'{folder}/summary.json',z);configs.append(z['summary']);budget()
        outcome=decision(configs);write('results/E1138/v1/summary.json',dict(outcome=outcome,configurations=configs,proper_complete_suffix=True,complete_full_line=False));write('results/E1138/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,lines=completed,suffix_events=events,max_old_full_prefix_suffix_residual=maxfull,output_bytes=nbytes));budget();save('results/E1138/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1138complete',outcome,completed,events,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:write('results/E1138/v1/original_active_partial.json',dict(**active,error=dict(type=type(e).__name__,message=str(e))))
        write('results/E1138/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),lines=completed,suffix_events=events,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
