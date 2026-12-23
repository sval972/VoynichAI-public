"""Single frozen protected-tail producer; refuses before protected I/O absent authority."""
import sys,time,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1151_io import *
from src.statistics.noninitial_transport import project,evaluate,MODELS
from src.statistics.noninitial_projection import score,bootstrap,decision
from src.statistics.shared_count_transport import readiness
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows

def main():
    start=time.monotonic();p,a=authorize();out='results/E1151/v1';(R/out).mkdir(parents=True,exist_ok=False);completed=[];configs=[];lines=0;factors=0
    write('data/metadata/E1151_preregistration.json',dict(preparation_sha256=sha(PREP),code_freeze_sha256=sha(CODE),model_freeze_sha256=sha(MODEL),approval_sha256=sha(APPROVAL),before_protected_read=True))
    def budget():
        assert time.monotonic()-start<p['phase_seconds'],'900secondcap';assert sum(x.stat().st_size for x in (R/out).rglob('*') if x.is_file())<p['output_cap_bytes'],'128MiBcap'
    try:
        bundles=models();split=load('data/metadata/folio_split.json');projected={};readies=[]
        for view in ('ZL_EVA','IT_EVA'):
            alphabet=bundles[view][0]['global_snapshot']['alphabet']
            assert all(f['global_snapshot']['alphabet']==alphabet for f in bundles[view])
            with read_pass(out,'producer',view,p,a) as stream:rows=project(stream,p,split,alphabet)
            projected[view]=rows;completed.append(view);write(f'{out}/{view}/projected.json.gz',rows,True);r=readiness(rows,p['groups']);r['ready']=r['ready'] and r['nonempty_groups']==17;readies.append(dict(configuration=view,**r));budget();print(view,'projection checkpoint',len(rows),flush=True)
        write(f'{out}/readiness.json',readies)
        if not all(x['ready'] for x in readies):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,view in enumerate(('ZL_EVA','IT_EVA')):
                folds=bundles[view];rows=projected[view];bygroup={g:[] for g in p['groups']}
                laws={f['fold']:{'FULL_PROFILE':{c:FrozenRows(f['profiles'][c]) for c in ('A','B')},'EMISSION_MAIN_EFFECT':{c:TiltRows(f['global_snapshot'],f['bias_fits'][c]) for c in ('A','B')}} for f in folds}
                for r in rows:
                    components={}
                    for f in folds:
                        j=f['fold'];components[str(j)]={}
                        for m in MODELS:
                            components[str(j)][m]={}
                            for c in ('A','B'):
                                result=score(laws[j][m][c],f['kernels']['models'][m][c],r['tail'],r['K']);components[str(j)][m][c]=result['conditional_tail_log_probability'];factors+=len(result['events'])+1
                    z=dict(**r,component_log_probabilities=components);write(f'{out}/{view}/prediction_{r["source_index"]}.json.gz',z,True);bygroup[r['group']].append(z);lines+=1
                    if lines%25==0:budget()
                gs=[]
                for g,rs in sorted(bygroup.items()):
                    result=evaluate(rs,folds);z=dict(group=g,lines=len(rs),observed_glyphs=sum(r['observed_glyphs'] for r in rs),source_indices=[r['source_index'] for r in rs],**result);write(f'{out}/{view}/group_{g}.json',z);gs.append(z);budget()
                b=bootstrap(gs,1151000+vi);write(f'{out}/{view}/bootstrap.json',b);write(f'{out}/{view}/summary.json',dict(configuration=view,summary=b['summary'],lines=len(rows),groups=len(gs)));configs.append(b['summary']);print(view,'scores checkpoint',lines,round(time.monotonic()-start,2),flush=True)
            outcome=decision(configs)
        write(f'{out}/summary.json',dict(outcome=outcome,configurations=configs,previously_used_VAL_not_pristine=True,newfit=False));write(f'{out}/complete.json',dict(outcome=outcome,seconds=time.monotonic()-start,lines=lines,event_factors_including_arrivals=factors,producer_passes=completed,unused_passes_retired=outcome.startswith('UNASSESSABLE')));budget();write('results/E1151/production_output_freeze.json',dict(bindings={x.relative_to(R).as_posix():sha(x.relative_to(R)) for x in (R/out).rglob('*') if x.is_file()}));print('E1151complete',outcome,flush=True)
    except BaseException as e:
        write(f'{out}/FAILED.json',dict(outcome='UNASSESSABLE',type=type(e).__name__,message=str(e),seconds=time.monotonic()-start,original_partial=True,lines=lines,all_unused_passes_retired=True));raise
if __name__=='__main__':main()
