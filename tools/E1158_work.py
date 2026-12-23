"""One frozen standing-authorized source pass/phase; length-only DP transport."""
import sys,time,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1158_io import *
from src.statistics.invariant_shape_transport import project
from src.statistics import shared_rank_calibration as rank
from src.statistics.cohort_shape_calibration import decision
from tools import E1158_oracle as rank_oracle
from src.statistics.invariant_wordshape import forward
from tools.E1155_oracle import backward
from src.statistics.word_budget_sampling import ConditionalWordSampler
from tools.E1128_count_oracle import CountOracle
from src.statistics.shared_count_transport import readiness
from src.statistics.persistent_profiles import mixtures
from tools.E1142_profile_oracle import integrated

from tools.audit_E1141 import near_tree

def run(audit=False):
    start=time.monotonic();p,app=authorize();out='results/E1158/v1';phase='auditor' if audit else 'producer'
    if audit:
        assert not (R/'results/E1158/original_audit_failure.json').exists() and not (R/'results/E1158/audit.json').exists();assert not load(f'{out}/complete.json')['outcome'].startswith('UNASSESSABLE')
        check(load('results/E1158/production_output_freeze.json')['bindings'])
    else:
        (R/out).mkdir(parents=True,exist_ok=False);write('data/metadata/E1158_preregistration.json',dict(preparation_sha256=sha(PREP),code_freeze_sha256=sha(CODE),model_freeze_sha256=sha(MODEL),standing_grant_sha256=sha(GRANT),authority_application_sha256=sha(APPLICATION),before_protected_read=True,source_passes_per_file_phase=1))
    done=0;steps=0;maxline=0.;maxgroup=0.;maxarrival=0.;marginals=0;groupsdone=0;configs=[];opened=[]
    def budget():assert time.monotonic()-start<900 and steps<=500000 and sum(x.stat().st_size for x in (R/out).rglob('*') if x.is_file())<128*1024**2
    try:
        bundle=models();split=load('data/metadata/folio_split.json');frames={};readies=[]
        for view in ('ZL_EVA','IT_EVA'):
            alphabet=bundle[view][0]['kernels']['models']['FULL_PROFILE']['A']['glyphs'];assert all(f['kernels']['models']['FULL_PROFILE'][c]['glyphs']==alphabet for f in bundle[view] for c in ('A','B'))
            with read_pass(out,phase,view,p,app) as source:rows=project(source,p,split,alphabet,audit)
            opened.append(view);frames[view]=rows;ready=readiness(rows,p['groups']);ready['ready']=ready['ready'] and ready['nonempty_groups']==17;readies.append(dict(configuration=view,**ready));path=f'{out}/{view}/length_frame.json.gz'
            if audit:near_tree(rows,gz(path))
            else:write(path,rows,True)
            budget();print(phase,view,'source projected',len(rows),flush=True)
        if audit:near_tree(readies,load(f'{out}/readiness.json'))
        else:write(f'{out}/readiness.json',readies)
        if not all(r['ready'] for r in readies):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,view in enumerate(('ZL_EVA','IT_EVA')):
                rows=frames[view];components={r['source_index']:{} for r in rows};folds=bundle[view]
                for f in folds:
                    j=f['fold'];ks=f['kernels']['models']['FULL_PROFILE'];engines={}
                    for c in ('A','B'):
                        e=(CountOracle if audit else ConditionalWordSampler)(f['profiles'][c]);engines[c]=e;assert list(e.gs)==ks[c]['glyphs']
                        if not audit:r0=e.first@e.absorb[:e.g,1:];d=max(abs(x-y) for x,y in zip(r0,ks[c]['arrival_mass']));maxarrival=max(maxarrival,d);assert d<=1e-10
                    for r in rows:
                        parts={c:(backward if audit else forward)(engines[c],ks[c],r['lengths'],r['K']) for c in ('A','B')};ells={c:x['conditional_shape_log_probability'] for c,x in parts.items()};steps+=sum(x['propagation_steps'] for x in parts.values());one=(integrated if audit else mixtures)([ells],f['prior_A']);assert one['GROUP_STYLE']==one['IID_STYLE'];marginals+=1;z=dict(**r,model_fold=j,components=parts,component_log_probabilities=ells,single_line_marginals_identical=True);path=f'{out}/{view}/fold{j}/prediction_{r["source_index"]}.json.gz'
                        if audit:
                            saved=gz(path);near_tree(z,saved);maxline=max(maxline,*[abs(parts[c]['conditional_shape_log_probability']-saved['components'][c]['conditional_shape_log_probability']) for c in ('A','B')])
                        else:write(path,z,True)
                        components[r['source_index']][str(j)]=ells;done+=1
                        if done%25==0:budget()
                    print(phase,view,j,'componentlines',done,'steps',steps,round(time.monotonic()-start,2),flush=True)
                gs=[]
                for g in p['groups']:
                    rs=[dict(**r,component_log_probabilities=components[r['source_index']]) for r in rows if r['group']==g];vals=(rank_oracle if audit else rank).leaf(rs,folds);z=dict(group=g,lines=len(rs),source_indices=[r['source_index'] for r in rs],observed_words=sum(r['observed_words'] for r in rs),fold_class_log_probabilities=vals);path=f'{out}/{view}/group_{g}.json'
                    if audit:
                        saved=load(path);near_tree(z,saved);maxgroup=max(maxgroup,*[abs(v[c]-saved['fold_class_log_probabilities'][j][c]) for j,v in enumerate(vals) for c in ('A','B')])
                    else:write(path,z)
                    gs.append(z);groupsdone+=1
                gs.sort(key=lambda g:g['group']);priors=[f['prior_A'] for f in folds];engine=rank_oracle if audit else rank;point=engine.score(gs,priors);b=engine.bootstrap(gs,priors,1158000+vi);path=f'{out}/{view}/bootstrap.json'
                if audit:near_tree(b,load(path))
                else:write(path,b)
                configs.append(dict(configuration=view,point=point,range=b['range'],lines=len(rows),groups=len(gs),observed_words=sum(g['observed_words'] for g in gs)));budget()
            outcome=decision(configs)
        summary=dict(outcome=outcome,configurations=configs,newfit=False,previously_used_VAL_not_pristine=True,no_glyph_identities_or_firstword_scoring_inputs=True);receipt=dict(outcome=outcome,seconds=time.monotonic()-start,source_passes=opened,lines=sum(len(x) for x in frames.values()),component_lines=done,groups=groupsdone,propagation_steps=steps,single_line_marginal_checks=marginals,max_line_residual=maxline,max_group_gain_residual=maxgroup,max_rebuilt_arrival_residual=maxarrival,all_unused_passes_retired=outcome.startswith('UNASSESSABLE'))
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1158/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1158/production_output_freeze.json',dict(bindings={x.relative_to(R).as_posix():sha(x.relative_to(R)) for x in (R/out).rglob('*') if x.is_file()}))
        print('E1158auditPASS' if audit else 'E1158complete',outcome,flush=True)
    except BaseException as e:
        started=[v for v in ('ZL_EVA','IT_EVA') if (R/f'{out}/{phase}_{v}_source_started.json').exists()];write('results/E1158/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,component_lines=done,propagation_steps=steps,source_passes_started=started,all_unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
