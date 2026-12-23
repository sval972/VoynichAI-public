import sys,time,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1152_io import *
from src.statistics.spacing_profile_robustness import frame,POLICIES
from src.statistics.noninitial_projection import project,score,bootstrap
from src.statistics.noninitial_transport import MODELS
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from src.statistics.persistent_profiles import mixtures
from src.statistics.profile_joint_generation import count_log

def main():
    start=time.monotonic();verify();out='results/E1152/v1';(R/out).mkdir(parents=True,exist_ok=False);done=0
    def budget():assert time.monotonic()-start<900 and sum(x.stat().st_size for x in (R/out).rglob('*') if x.is_file())<128*1024**2
    try:
        selected,excluded,ready=frame(records(),load(MEMBERS),scope(),load('data/metadata/folio_split.json'));write(f'{out}/frame.json.gz',dict(selected=selected,excluded=excluded,readiness=ready),True);print('E1152readiness',ready,flush=True);budget();summaries=[];factors=0
        if not ready['ready']:outcome='UNASSESSABLE_SUPPORT'
        else:
            bundle=models()['ZL_EVA'];laws={j:{'FULL_PROFILE':{c:FrozenRows(f['profiles'][c]) for c in ('A','B')},'EMISSION_MAIN_EFFECT':{c:TiltRows(f['global_snapshot'],f['bias_fits'][c]) for c in ('A','B')}} for j,f in enumerate(bundle)}
            for policy in POLICIES:
                gs={}
                for r in selected:
                    f=bundle[r['fold']];obs=project(' '.join(r['policies'][policy]['tokens']));lps={m:{} for m in MODELS}
                    for m in MODELS:
                        for c in ('A','B'):
                            x=score(laws[r['fold']][m][c],f['kernels']['models'][m][c],obs['tail'],obs['K']);lps[m][c]=x['conditional_tail_log_probability'];factors+=len(x['events'])+1
                    z=dict(locus=r['locus'],group=r['group'],page=r['page'],fold=r['fold'],source_index=r['policies'][policy]['source_index'],**obs,component_log_probabilities=lps,analysis_role='train');write(f'{out}/{policy}/prediction_{z["source_index"]}.json.gz',z,True);gs.setdefault(r['group'],[]).append(z);done+=1
                    if done%25==0:budget()
                results=[]
                for g,rs in sorted(gs.items()):
                    f=bundle[rs[0]['fold']];assert all(r['fold']==f['fold'] for r in rs);common=count_log([r['K'] for r in rs],f['mu']);lp={m:common+mixtures([r['component_log_probabilities'][m] for r in rs],f['prior_A'])['GROUP_STYLE'] for m in MODELS};gain=(lp[MODELS[0]]-lp[MODELS[1]])/math.log(2);z=dict(group=g,fold=f['fold'],source_indices=[r['source_index'] for r in rs],lines=len(rs),observed_glyphs=sum(r['observed_glyphs'] for r in rs),common_count_log_probability=common,full_observed_record_log_probabilities=lp,gain_bits=gain);write(f'{out}/{policy}/group_{g}.json',z);results.append(z)
                b=bootstrap(results,1152000);write(f'{out}/{policy}/bootstrap.json',b);summaries.append(dict(policy=policy,summary=b['summary'],lines=len(selected),groups=len(results),observed_glyphs=sum(x['observed_glyphs'] for x in results)));print(policy,'checkpoint',done,round(time.monotonic()-start,2),flush=True)
            ss=[x['summary'] for x in summaries];outcome='CONTEXT_ROBUST_TO_SPLIT_JOIN' if all(s['mean']>.005 and s['low']>0 for s in ss) else 'EMISSION_ADVANTAGE_BOTH_POLICIES' if all(s['mean']<-.005 and s['high']<0 for s in ss) else 'ROBUSTNESS_CRITERION_NOT_MET'
        write(f'{out}/summary.json',dict(outcome=outcome,policies=summaries,newfit=False));write(f'{out}/complete.json',dict(outcome=outcome,seconds=time.monotonic()-start,lines=done,event_factors_including_arrivals=factors,source_decompression_passes=1));budget();write('results/E1152/production_output_freeze.json',dict(bindings={x.relative_to(R).as_posix():sha(x.relative_to(R)) for x in (R/out).rglob('*') if x.is_file()}));print('E1152complete',outcome,flush=True)
    except BaseException as e:
        write(f'{out}/FAILED.json',dict(outcome='UNASSESSABLE',type=type(e).__name__,message=str(e),original_partial=True,lines=done));raise
if __name__=='__main__':main()
