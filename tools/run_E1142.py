"""First bounded metadata gate and latent profile fullgroup prediction."""
import sys,time,math,unittest
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1142_io import load,sha,verify,inputs,identity,fold_spec,group_baselines,VIEWS,save
from tools.E1142_metadata import read_producer,classify_and_join
from src.statistics.persistent_profiles import build_profiles,raw_score,mixtures,bootstrap,decision
from src.statistics.eligible_line import FrozenRows
from src.statistics.word_budget_sampling import ConditionalWordSampler

def main():
    start=time.monotonic();reg=load('data/metadata/E1142_preregistration.json');verify(reg);assert load('data/metadata/E1142_qualification.json')['feasible'];suite=unittest.TestSuite()
    for pattern in ('test_word_budget_sampling.py','test_persistent_profiles.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pattern))
    tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful();paths=['src/statistics/persistent_profiles.py','tools/E1142_metadata.py','tools/E1142_profile_oracle.py','tools/E1142_io.py','tools/run_E1142.py','tools/audit_E1142.py','tools/E1142_metadata_oracle.py','tools/qualify_E1142.py','tests/test_persistent_profiles.py','data/metadata/E1142_qualification.json','tools/E1140_io.py','tools/E1136_inputs.py'];save('data/metadata/E1142_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_metadata_values_and_fit=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}));out=R/'results/E1142/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;completed=0;fitted=0;active=None;maxbaseline=0.;one_line_checks=0
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap'
    def freeze():save('results/E1142/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}))
    write('results/E1142/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),target_class_unobserved=True,common_count_law='EXACT E1129SHAREDWORD',newfits='annotation-informed stationary c2 profiles only',metadata_new_scope_passes=2))
    try:
        allrows={view:inputs(view) for view in VIEWS};active=dict(stage='metadata_source_and_support')
        try:
            projected,receipt=read_producer();write('results/E1142/v1/metadata_projection.json.gz',projected,True);write('results/E1142/v1/producer_metadata_receipt.json',receipt);frame=classify_and_join(projected,allrows);write('results/E1142/v1/metadata_frame.json',frame);ready=frame['passes']
        except BaseException as e:
            write('results/E1142/v1/original_source_gate_error.json',dict(type=type(e).__name__,message=str(e),original_partial=True));ready=False
        if not ready:
            write('results/E1142/v1/complete.json',dict(complete=True,outcome='UNASSESSABLE_SOURCE_OR_SUPPORT',seconds=time.monotonic()-start,component_word_fits_absent=True,target_scores_absent=True,auditor_metadata_pass_retired=True,remaining_metadata_passes=0));freeze();print('E1142source/supportUNASSESSABLE; no wordfits; unusedauditpassretired',flush=True);return
        active=None;budget();print('E1142source/readinessPASS', {v:frame['readiness'][v]['exact_eligible_joins'] for v in VIEWS},round(time.monotonic()-start,2),flush=True);configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1142/v1/{view}';(R/folder).mkdir();rows=allrows[view];baselines=group_baselines(view,rows);source={'ZL_EVA':'ZL','IT_EVA':'IT'}[view];teacher=frame['teachers'][source];bygroup=defaultdict(list)
            for f in range(5):
                active=dict(configuration=view,fold=f,stage='component_fit');sp=fold_spec(view,f,rows);fit=build_profiles(sp['snapshot'],sp['fit'],teacher);assert fit['fit_known_groups']=={c:frame['readiness'][view]['fit_folds'][f]['classes'][c]['groups'] for c in ('A','B')};laws={c:FrozenRows(fit['models'][c]) for c in ('A','B')};engines={c:ConditionalWordSampler(fit['models'][c]) for c in ('A','B')};fitted+=2;ff=f'{folder}/fold{f}';(R/ff).mkdir();write(f'{ff}/fit.json.gz',dict(fit=fit,bindings=sp['bindings'],fit_source_indices=[r['source_index'] for r in sp['fit']],evaluation_source_indices=[r['source_index'] for r,b in sp['target']],target_labels_supplied=False),True);wordlogs={};budget()
                for r,b in sp['target']:
                    active=dict(configuration=view,stage='target_score',**identity(r),bindings=b['bindings']);line=r['original_line'];K=len(r['cuts'])+1;components={};ells={}
                    for c in ('A','B'):
                        x=raw_score(laws[c],line);countlog=engines[c].word_log(K);lp=x['raw_log_probability']-countlog;assert lp<=1e-9;components[c]=dict(**x,initial_probability=str(laws[c].first[line[0]]),count_log_probability=countlog,conditional_spelling_log_probability=lp);ells[c]=lp
                    wordlogs[str(K)]={c:components[c]['count_log_probability'] for c in ('A','B')};single=mixtures([ells],fit['prior_A_exact']);assert single['GROUP_STYLE']==single['IID_STYLE'];one_line_checks+=1;oldcond=b['GLOBAL_raw_log_probability']-b['GLOBAL_count_log_probability'];item=dict(**identity(r),bindings=b['bindings'],glyphs=len(r['stream']),word_count_charged_by_common_law=K,GLOBAL_raw_log_probability=b['GLOBAL_raw_log_probability'],GLOBAL_count_log_probability=b['GLOBAL_count_log_probability'],GLOBAL_conditional_spelling_log_probability=oldcond,components=components,IID_single_line_log_probability=single['IID_STYLE'],prior_A_exact=fit['prior_A_exact'],target_label_supplied=False);write(f'{ff}/prediction_{r["source_index"]}.json.gz',item,True);bygroup[r['group']].append(item);completed+=1;active=None
                    if completed%25==0:budget()
                write(f'{ff}/word_count_logs.json',wordlogs);print(view,f,'profilefits/predictions',completed,round(time.monotonic()-start,2),flush=True)
            gs=[]
            for g,b in baselines.items():
                rs=bygroup[g];old=b['original'];oldcond=math.fsum(r['GLOBAL_conditional_spelling_log_probability'] for r in rs);d=abs(oldcond-old['score']['conditional_character_log_probability']);maxbaseline=max(maxbaseline,d);assert d<=1e-8;priors={r['prior_A_exact'] for r in rs};assert len(priors)==1;prior=priors.pop();ell=[{c:r['components'][c]['conditional_spelling_log_probability'] for c in ('A','B')} for r in rs];mix=mixtures(ell,prior);oldfull=old['score']['full_group_log_probabilities']['SHARED'];count=oldfull-oldcond;full=dict(GLOBAL=oldfull,GROUP_STYLE=count+mix['GROUP_STYLE'],IID_STYLE=count+mix['IID_STYLE']);assert all(v<=1e-8 for v in full.values());gains=dict(GROUP_over_GLOBAL=(full['GROUP_STYLE']-oldfull)/math.log(2),GROUP_over_IID=(full['GROUP_STYLE']-full['IID_STYLE'])/math.log(2),IID_over_GLOBAL=(full['IID_STYLE']-oldfull)/math.log(2));assert abs(gains['GROUP_over_GLOBAL']-gains['GROUP_over_IID']-gains['IID_over_GLOBAL'])<=1e-8;z=dict(group=g,fold=old['fold'],lines=old['lines'],glyphs=old['glyphs'],source_indices=[r['source_index'] for r in rs],old_group_path=b['path'],old_group_sha256=b['sha256'],prior_A_exact=prior,COMMON_count_log_probability=count,GLOBAL_conditional_spelling_log_probability=oldcond,mixture=mix,full_group_log_probabilities=full,gains_bits=gains,singleton_identity=(len(rs)==1),target_label_supplied=False);write(f'{folder}/group_{g}.json',z);gs.append(z)
            bs=bootstrap(gs,1142000+vi);write(f'{folder}/bootstrap.json',bs);write(f'{folder}/summary.json',dict(configuration=view,groups=len(gs),lines=len(rows),glyphs=sum(g['glyphs'] for g in gs),summary=bs['summary']));configs.append(bs['summary']);budget()
        outcome=decision(configs);write('results/E1142/v1/summary.json',dict(outcome=outcome,configurations=configs,target_class_unobserved=True,common_count_law='EXACT E1129SHAREDWORD'));write('results/E1142/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,component_fits=fitted,target_lines=completed,one_line_marginal_checks=one_line_checks,max_old_group_conditional_residual=maxbaseline,producer_metadata_passes=1,auditor_metadata_passes_remaining=1,output_bytes=nbytes));budget();freeze();print('E1142complete',outcome,completed,fitted,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:write('results/E1142/v1/original_active_partial.json',dict(**active,error=dict(type=type(e).__name__,message=str(e))))
        write('results/E1142/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),target_lines=completed,component_fits=fitted,seconds=time.monotonic()-start,original_partial=True,auditor_metadata_pass_retired=True,remaining_metadata_passes=0));raise
if __name__=='__main__':main()
