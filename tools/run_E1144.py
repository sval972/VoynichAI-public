"""One prospective monotone count/style score using frozen derived predictions."""
import sys,time,math,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1144_io import load,sha,verify,inputs,fold,VIEWS,save
from src.statistics.count_style_coupling import orientation,evaluate,bootstrap,decision
from src.statistics.profile_joint_generation import count_log

def main():
    start=time.monotonic();reg=load('data/metadata/E1144_preregistration.json');verify(reg);assert load('data/metadata/E1144_qualification.json')['feasible'];tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_count_style_coupling.py'));assert tests.wasSuccessful();ps=['src/statistics/count_style_coupling.py','tools/E1144_io.py','tools/E1144_oracle.py','tools/run_E1144.py','tools/audit_E1144.py','tools/qualify_E1144.py','tests/test_count_style_coupling.py','data/metadata/E1144_qualification.json','tools/E1143_io.py','tools/E1131_inputs.py','src/statistics/profile_joint_generation.py'];save('data/metadata/E1144_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_target_reweighting=True,tests=tests.testsRun,bindings={p:sha(p) for p in ps}));out=R/'results/E1144/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;done=0;lines=0;active=None;maxold=0.;configs=[]
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'300secondphasecap'
    write('results/E1144/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),original_metadata_reads=0,newfit=False,original_generated_body_reads=0,all_counts_and_text_charged=True))
    try:
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1144/v1/{view}';(R/folder).mkdir();active=dict(configuration=view,stage='original_TRAIN_identity');rows=inputs(view);gs=[]
            for f in range(5):
                active=dict(configuration=view,fold=f,stage='derived_projection');sp=fold(view,f,rows);o=orientation(sp['profiles']);write(f'{folder}/fit_fold{f}.json',dict(orientation=o,prior=sp['prior'],mu=sp['mu'],bindings=sp['bindings'],newfit=False));budget()
                for group,old in sp['groups'].items():
                    active=dict(configuration=view,fold=f,group=group,records=old['records']);rs=old['records'];ks=[r['K'] for r in rs];ells=[r['component_logs'] for r in rs];effect=evaluate(ks,ells,sp['prior'],sp['mu'],o);count=count_log(ks,sp['mu']);base=old['baseline'];d=max(abs(count-base['COMMON_count_log_probability']),abs(effect['INDEPENDENT_conditional_log_probability']-base['mixture']['GROUP_STYLE']),abs(count+effect['INDEPENDENT_conditional_log_probability']-base['full_group_log_probabilities']['GROUP_STYLE']));maxold=max(maxold,d);assert d<=1e-8
                    full={m:count+effect[k+'_conditional_log_probability'] for m,k in (('INDEPENDENT_STATE','INDEPENDENT'),('MONOTONE_STATE','MONOTONE'))};assert all(x<=1e-8 for x in full.values());assert abs((full['MONOTONE_STATE']-full['INDEPENDENT_STATE'])/math.log(2)-effect['gain_bits'])<=1e-8
                    z=dict(group=group,fold=f,lines=len(rs),glyphs=sum(r['glyphs'] for r in rs),source_indices=[r['source_index'] for r in rs],projection=rs,baseline_path=old['baseline_path'],baseline_sha256=sha(old['baseline_path']),mu=sp['mu'],prior_A=sp['prior'],orientation=o,common_count_log_probability=count,full_group_log_probabilities=full,**effect);write(f'{folder}/group_{group}.json',z);gs.append(z);done+=1;lines+=len(rs);active=None;budget()
                print(view,f,'frozen coupledgroups',done,round(time.monotonic()-start,2),flush=True)
            gs.sort(key=lambda g:g['group']);b=bootstrap(gs,1144000+vi);write(f'{folder}/bootstrap.json',b);write(f'{folder}/summary.json',dict(configuration=view,groups=len(gs),lines=sum(g['lines'] for g in gs),summary=b['summary']));configs.append(b['summary'])
        result=decision(configs);write('results/E1144/v1/summary.json',dict(outcome=result,configurations=configs));write('results/E1144/v1/complete.json',dict(complete=True,outcome=result,seconds=time.monotonic()-start,groups=done,lines=lines,max_old_baseline_residual=maxold,output_bytes=nbytes));budget();save('results/E1144/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1144complete',result,done,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:write('results/E1144/v1/original_active_partial.json.gz',dict(**active,error=dict(type=type(e).__name__,message=str(e))),True)
        write('results/E1144/v1/FAILED.json',dict(outcome='UNASSESSABLE',type=type(e).__name__,message=str(e),groups=done,lines=lines,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
