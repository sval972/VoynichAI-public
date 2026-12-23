"""Fixed page-versus-group latent law; support before new likelihood effects."""
import sys,time,math,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1147_io import load,sha,verify,inputs,fold,VIEWS,save
from src.statistics.page_leaf_profiles import support,evaluate,bootstrap,decision
from src.statistics.profile_joint_generation import count_log

def main():
    start=time.monotonic();reg=load('data/metadata/E1147_preregistration.json');verify(reg);assert load('data/metadata/E1147_qualification.json')['feasible'];tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_page_leaf_profiles.py'));assert tests.wasSuccessful();ps=['src/statistics/page_leaf_profiles.py','tools/E1147_io.py','tools/E1147_oracle.py','tools/run_E1147.py','tools/audit_E1147.py','tools/qualify_E1147.py','tests/test_page_leaf_profiles.py','data/metadata/E1147_qualification.json','src/statistics/profile_joint_generation.py','tools/E1143_io.py','tools/E1131_inputs.py'];save('data/metadata/E1147_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_support_PAGE_scores=True,tests=tests.testsRun,bindings={p:sha(p) for p in ps}));out=R/'results/E1147/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;done=0;lines=0;active=None;maxbaseline=0.;single=0
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'300secondphasecap'
    def freeze():save('results/E1147/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}))
    write('results/E1147/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),newfit=False,original_metadata_or_protected_or_image_reads=0,old_generated_body_reads=0,common_countlaw='exact E1129SHAREDWORD',same_individual_page_marginals=True))
    try:
        allrows={v:inputs(v) for v in VIEWS};gate={v:support(rs) for v,rs in allrows.items()};write('results/E1147/v1/support.json',gate);budget()
        if not all(g['passes'] for g in gate.values()):
            write('results/E1147/v1/complete.json',dict(complete=True,outcome='UNASSESSABLE_SUPPORT',native_effects_absent=True,seconds=time.monotonic()-start,output_bytes=nbytes));freeze();print('E1147supportUNASSESSABLE no effects',flush=True);return
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1147/v1/{view}';(R/folder).mkdir();rows=allrows[view];gs=[]
            for f in range(5):
                active=dict(configuration=view,fold=f,stage='derived likelihood identity');sp=fold(view,f,rows);write(f'{folder}/bindings_fold{f}.json',dict(prior=sp['prior'],mu=sp['mu'],bindings=sp['bindings'],newfit=False));budget()
                for group,old in sp['groups'].items():
                    rs=old['records'];active=dict(configuration=view,fold=f,group=group,projection=rs);x=evaluate(rs,sp['prior']);count=count_log([r['K'] for r in rs],sp['mu']);baseline=old['baseline'];d=max(abs(count-baseline['COMMON_count_log_probability']),abs(x['GROUP_conditional_log_probability']-baseline['mixture']['GROUP_STYLE']),abs(count+x['GROUP_conditional_log_probability']-baseline['full_group_log_probabilities']['GROUP_STYLE']));maxbaseline=max(maxbaseline,d);assert d<=1e-8;full=dict(GROUP_PROFILE=count+x['GROUP_conditional_log_probability'],PAGE_PROFILE=count+x['PAGE_conditional_log_probability']);assert all(v<=1e-8 for v in full.values());assert abs((full['GROUP_PROFILE']-full['PAGE_PROFILE'])/math.log(2)-x['gain_bits'])<=1e-8
                    z=dict(group=group,fold=f,lines=len(rs),glyphs=sum(r['glyphs'] for r in rs),source_indices=[r['source_index'] for r in rs],projection=rs,prior_A=sp['prior'],mu=sp['mu'],common_count_log_probability=count,full_group_log_probabilities=full,baseline_path=old['baseline_path'],baseline_sha256=sha(old['baseline_path']),**x);write(f'{folder}/group_{group}.json',z);gs.append(z);done+=1;lines+=len(rs);single+=x['singlepage_identity'];active=None;budget()
                print(view,f,'page/groupprofilegroups',done,round(time.monotonic()-start,2),flush=True)
            gs.sort(key=lambda g:g['group']);b=bootstrap(gs,1147000+vi);write(f'{folder}/bootstrap.json',b);write(f'{folder}/summary.json',dict(configuration=view,groups=len(gs),lines=sum(g['lines'] for g in gs),summary=b['summary']));configs.append(b['summary'])
        outcome=decision(configs);write('results/E1147/v1/summary.json',dict(outcome=outcome,configurations=configs));write('results/E1147/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,groups=done,lines=lines,singlepage_identities=single,max_old_baseline_residual=maxbaseline,output_bytes=nbytes));budget();freeze();print('E1147complete',outcome,done,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:write('results/E1147/v1/original_active_partial.json.gz',dict(**active,error=dict(type=type(e).__name__,message=str(e))),True)
        write('results/E1147/v1/FAILED.json',dict(outcome='UNASSESSABLE',type=type(e).__name__,message=str(e),groups=done,lines=lines,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
