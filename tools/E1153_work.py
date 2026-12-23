"""Bounded orchestration; audit branches use separate frame/count/density math."""
import sys,time,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1151_io import load,sha,write,gz,models
from src.statistics.productive_q_words import START
from src.statistics.noninitial_projection import bootstrap
from src.statistics.word_budget_sampling import ConditionalWordSampler
from tools.E1131_sampling_oracle import SamplingOracle
from src.statistics.eligible_line import FrozenRows
from tools.E1124_line_oracle import LineOracle
from src.statistics.persistent_profiles import mixtures
from tools.E1142_profile_oracle import integrated
from src.statistics.profile_joint_generation import count_log
from tools.E1144_oracle import count_log as oracle_count
from tools.audit_E1141 import near_tree,quantile
from src.statistics import full_line_carry as producer
from tools import E1153_oracle as auditor
MODELS=('RESET','CARRY')

def run(audit=False):
    start=time.monotonic();reg=load('data/metadata/E1153_preregistration.json')
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    for p,h in load('data/metadata/E1151_model_freeze.json')['bindings'].items():assert sha(p)==h,p
    out='results/E1153/v1';module=auditor if audit else producer
    if audit:
        assert load(f'{out}/complete.json')['outcome']!='UNASSESSABLE_SUPPORT'
        for p,h in load('results/E1153/production_output_freeze.json')['bindings'].items():assert sha(p)==h,p
    else:(R/out).mkdir(parents=True,exist_ok=False)
    done=0;tables=0;coeffs=0;factors=0;maxline=0.;maxkernel=0.;maxgroup=0.;configs=[]
    def budget():assert time.monotonic()-start<900 and sum(x.stat().st_size for x in (R/out).rglob('*') if x.is_file())<128*1024**2
    try:
        bundle=models();split=load('data/metadata/folio_split.json');frames={};readies=[]
        for view in ('ZL_EVA','IT_EVA'):
            packet=gz(f'results/E1134/v1/{view}/frame.json.gz');rows,ready=module.frame(packet,split);frames[view]=rows;readies.append(dict(configuration=view,**ready));x=dict(rows=rows,readiness=ready)
            if audit:near_tree(x,gz(f'{out}/{view}/frame.json.gz'))
            else:write(f'{out}/{view}/frame.json.gz',x,True)
        if not all(x['ready'] for x in readies):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,view in enumerate(('ZL_EVA','IT_EVA')):
                rows=frames[view];by={r['locus']:r for r in rows};gs=[]
                for f in bundle[view]:
                    j=f['fold'];laws={};ts={}
                    for c in ('A','B'):
                        laws[c]=(LineOracle if audit else FrozenRows)(f['profiles'][c]);engine=(SamplingOracle(f['profiles'][c],start+900) if audit else ConditionalWordSampler(f['profiles'][c]));t=module.count_table(engine);maxkernel=max(maxkernel,max(abs(t['reset'][k]-f['kernels']['models']['FULL_PROFILE'][c]['word_count_log_probabilities'][k]) for k in range(1,65)));assert maxkernel<=1e-8
                        path=f'{out}/{view}/fold{j}/count_table_{c}.json'
                        if audit:
                            saved=load(path);ds=[abs(t['reset'][k]-saved['reset'][k]) for k in range(1,65)]+[abs(t['carry'][u][k]-saved['carry'][u][k]) for u in t['glyphs'] for k in range(1,65)];maxkernel=max(maxkernel,*ds);assert max(ds)<=1e-8
                        else:write(path,t)
                        ts[c]=t;tables+=1;coeffs+=64*(len(t['glyphs'])+1);budget()
                    groups={}
                    for r in rows:
                        if r['fold']!=j:continue
                        assert r['group'] not in reg['fit_groups'][view][str(j)];previous=by[r['predecessor_locus']]['line'][-1] if r['predecessor_locus'] else None;parts={m:{} for m in MODELS};ells={m:{} for m in MODELS}
                        for m in MODELS:
                            for c in ('A','B'):
                                x=module.score(laws[c],ts[c],r['line'],previous if m=='CARRY' else None);parts[m][c]=x;ells[m][c]=x['conditional_line_log_probability'];factors+=len(r['line'])+1
                        z=dict(**r,previous_last_glyph=previous,components=parts,component_log_probabilities=ells,analysis_role='train');path=f'{out}/{view}/fold{j}/prediction_{r["source_index"]}.json.gz'
                        if audit:
                            saved=gz(path);near_tree(z,saved);maxline=max(maxline,max(abs(parts[m][c]['conditional_line_log_probability']-saved['components'][m][c]['conditional_line_log_probability']) for m in MODELS for c in ('A','B')))
                        else:write(path,z,True)
                        if previous is None:assert parts['RESET']==parts['CARRY']
                        groups.setdefault(r['group'],[]).append(z);done+=1
                        if done%25==0:budget()
                    for g,rs in sorted(groups.items()):
                        common=(oracle_count if audit else count_log)([r['K'] for r in rs],f['mu']);lps={m:common+(integrated if audit else mixtures)([r['component_log_probabilities'][m] for r in rs],f['prior_A'])['GROUP_STYLE'] for m in MODELS};gain=(lps['CARRY']-lps['RESET'])/math.log(2);z=dict(group=g,fold=j,lines=len(rs),linked_lines=sum(r['predecessor_locus'] is not None for r in rs),observed_glyphs=sum(r['glyphs'] for r in rs),source_indices=[r['source_index'] for r in rs],common_count_log_probability=common,full_group_log_probabilities=lps,gain_bits=gain);path=f'{out}/{view}/group_{g}.json'
                        if not z['linked_lines']:assert gain==0
                        if audit:saved=load(path);near_tree(z,saved);maxgroup=max(maxgroup,abs(gain-saved['gain_bits']))
                        else:write(path,z)
                        gs.append(z)
                    print('audit' if audit else 'producer',view,j,'lines',done,round(time.monotonic()-start,2),flush=True)
                gs.sort(key=lambda g:g['group']);path=f'{out}/{view}/bootstrap.json'
                if audit:
                    saved=load(path);ix=np.random.Generator(np.random.PCG64(1153000+vi)).integers(0,len(gs),size=(2000,len(gs)));assert ix.tolist()==saved['indices'];vs=[g['gain_bits']/g['observed_glyphs'] for g in gs];draws=[math.fsum(vs[i] for i in row)/len(gs) for row in ix];assert max(abs(x-y) for x,y in zip(draws,saved['draws']))<=1e-10;s=dict(mean=math.fsum(vs)/len(gs),low=quantile(draws,.025),high=quantile(draws,.975),negative_groups=sum(v<0 for v in vs),pooled_bits_per_observed_glyph=math.fsum(g['gain_bits'] for g in gs)/sum(g['observed_glyphs'] for g in gs));near_tree(s,saved['summary'])
                else:b=bootstrap(gs,1153000+vi);write(path,b);s=b['summary']
                configs.append(dict(summary=s,groups=len(gs),no_link_groups=sum(not g['linked_lines'] for g in gs),**readies[vi]))
            ss=[c['summary'] for c in configs];outcome='COMPLETE_CARRY_ADVANTAGE' if all(s['mean']>.005 and s['low']>0 for s in ss) else 'COMPLETE_RESET_ADVANTAGE' if all(s['mean']<-.005 and s['high']<0 for s in ss) else 'UNRESOLVED'
        summary=dict(outcome=outcome,configurations=configs,readiness=readies,newfit=False)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,lines=done,count_tables=tables,count_log_coefficients=coeffs,event_factors=factors,max_line_residual=maxline,max_kernel_residual=maxkernel,max_group_gain_residual=maxgroup,source_frame_decompression_passes_per_file=1)
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1153/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1153/production_output_freeze.json',dict(bindings={x.relative_to(R).as_posix():sha(x.relative_to(R)) for x in (R/out).rglob('*') if x.is_file()}))
        print('E1153auditPASS' if audit else 'E1153complete',outcome,flush=True)
    except BaseException as e:
        write('results/E1153/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,lines=done));raise
if __name__=='__main__':run(audit='--audit' in sys.argv)
