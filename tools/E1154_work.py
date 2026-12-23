"""Frozen profile-renaming experiment; separate fit/density audit branches."""
import sys,time,math,re,json,gzip,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1151_io import load,sha,write,gz,models
from src.statistics.profile_renaming import fit,mapped
from tools.E1154_oracle import materialize,DenseObjective,remap
from src.statistics.eligible_line import FrozenRows
from tools.E1124_line_oracle import LineOracle
from src.statistics.noninitial_projection import score
from tools.E1150_oracle import score as oracle_score
from src.statistics.persistent_profiles import mixtures
from tools.E1142_profile_oracle import integrated
from src.statistics.profile_joint_generation import count_log
from tools.E1144_oracle import count_log as oracle_count
from tools.audit_E1141 import near_tree,quantile
CONTRASTS=('FULL_over_RENAMED','RENAMED_over_ONE_A')

def query(path,manifest):
    if not re.fullmatch(r'results/E1150/v1/(ZL_EVA|IT_EVA)/fold[0-4]/prediction_[0-9]+\.json\.gz',path):raise ValueError('Named derived TRAIN query only')
    b=(R/path).read_bytes();assert hashlib.sha256(b).hexdigest()==manifest[path];r=json.loads(gzip.decompress(b));assert r['firstword_spelling_or_length_input']is False and len(r['tail'].split(' '))==r['K']-1 and sum(len(w) for w in r['tail'].split(' '))==r['observed_glyphs'];return r

def resample(groups,seed,audit=False):
    ix=np.random.Generator(np.random.PCG64(seed)).integers(0,len(groups),size=(2000,len(groups)));summaries={};draws={}
    for contrast in CONTRASTS:
        values=[g['gain_bits'][contrast]/g['observed_glyphs'] for g in groups]
        ds=[math.fsum(values[i] for i in row)/len(groups) for row in ix] if audit else np.asarray(values)[ix].mean(axis=1).tolist()
        s=dict(mean=math.fsum(values)/len(groups),low=quantile(ds,.025) if audit else float(np.quantile(ds,.025)),high=quantile(ds,.975) if audit else float(np.quantile(ds,.975)),negative_groups=sum(v<0 for v in values),pooled_bits_per_observed_glyph=math.fsum(g['gain_bits'][contrast] for g in groups)/sum(g['observed_glyphs'] for g in groups));summaries[contrast]=s;draws[contrast]=ds
    return dict(indices=ix.tolist(),draws=draws,summaries=summaries)

def decision(ss):
    if all(s['FULL_over_RENAMED']['mean']>.005 and s['FULL_over_RENAMED']['low']>0 for s in ss):return 'RENAMING_VERSION_INSUFFICIENT'
    if all(s['FULL_over_RENAMED']['high']<.005 and s['RENAMED_over_ONE_A']['mean']>.01 and s['RENAMED_over_ONE_A']['low']>0 for s in ss):return 'RENAMING_PREDICTIVELY_SUFFICIENT_AT_MARGIN'
    return 'UNRESOLVED'

def run(audit=False):
    start=time.monotonic();reg=load('data/metadata/E1154_preregistration.json');assert load('data/metadata/E1154_qualification.json')['feasible']
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    for p,h in load('data/metadata/E1151_model_freeze.json')['bindings'].items():assert sha(p)==h,p
    out='results/E1154/v1'
    if audit:
        assert load(f'{out}/complete.json')['outcome']!='UNASSESSABLE_SEARCH'
        for p,h in load('results/E1154/production_output_freeze.json')['bindings'].items():assert sha(p)==h,p
    else:(R/out).mkdir(parents=True,exist_ok=False)
    nfit=0;done=0;factor=0;maxfit=0.;maxline=0.;maxgroup=0.;configs=[]
    def budget():assert time.monotonic()-start<900 and sum(x.stat().st_size for x in (R/out).rglob('*') if x.is_file())<128*1024**2
    try:
        bundle=models();fits={};converged=True
        # All fitting finishes before ANY TRAIN query spelling is opened.
        for view in ('ZL_EVA','IT_EVA'):
            fits[view]={}
            for f in bundle[view]:
                j=f['fold'];path=f'{out}/{view}/fold{j}/fit.json'
                if audit:
                    result=load(path);logs,cs,gs,at,bt=materialize(f['profiles']['A'],f['profiles']['B']);obj=DenseObjective(logs,cs,len(gs));ar=sorted(range(len(gs)),key=lambda i:(-at[gs[i]],gs[i]));br=sorted(range(len(gs)),key=lambda i:(-bt[gs[i]],gs[i]));rank=[None]*len(gs)
                    for b,a in zip(br,ar):rank[b]=a
                    assert result['glyphs']==list(gs) and result['event_count']==int(cs.sum()) and result['contexts']==len(f['profiles']['B']['c2']);assert [r['start'] for r in result['runs']]==['IDENTITY','FREQUENCY_RANK'];assert result['runs'][0]['trajectory'][0]['key']==list(range(len(gs))) and result['runs'][1]['trajectory'][0]['key']==rank
                    for r in result['runs']:maxfit=max(maxfit,obj.verify(r))
                    selected=min(result['runs'],key=lambda r:(-obj.score(r['key']),r['key']));assert selected['key']==result['selected_key'] and abs(obj.score(selected['key'])-result['selected_objective'])<=1e-8 and all(r['cap']==50 for r in result['runs']) and result['all_converged']==all(r['converged'] for r in result['runs'])
                else:result=fit(f['profiles']['A'],f['profiles']['B']);write(path,result)
                fits[view][j]=result;nfit+=1;converged=converged and result['all_converged'];budget();print('audit' if audit else 'producer','fit',view,j,result['all_converged'],round(time.monotonic()-start,2),flush=True)
        if not converged:outcome='UNASSESSABLE_SEARCH'
        else:
            manifest=load('results/E1150/manifest.json')['bindings'];split=load('data/metadata/folio_split.json')
            for vi,view in enumerate(('ZL_EVA','IT_EVA')):
                gs=[];viewdone=0
                for f in bundle[view]:
                    j=f['fold'];fitresult=fits[view][j];glyphs=fitresult['glyphs'];key=fitresult['selected_key'];law=(LineOracle if audit else FrozenRows)(f['profiles']['A']);other=LineOracle(f['profiles']['B']) if audit else None;ka=f['kernels']['models']['FULL_PROFILE']['A'];paths=sorted(p for p in manifest if p.startswith(f'results/E1150/v1/{view}/fold{j}/prediction_') and p.endswith('.json.gz'));groups={}
                    for p in paths:
                        r=query(p,manifest);assert r['fold']==j and r['group']not in reg['fit_groups'][view][str(j)] and split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages'];source=r['component_log_probabilities']['FULL_PROFILE'];newtail=(remap if audit else mapped)(r['tail'],glyphs,key);calculate=oracle_score if audit else score;mappedlp=calculate(law,ka,newtail,r['K'])['conditional_tail_log_probability'];identitylp=calculate(law,ka,r['tail'],r['K'])['conditional_tail_log_probability'];assert abs(identitylp-source['A'])<=1e-8
                        if audit:assert abs(oracle_score(other,f['kernels']['models']['FULL_PROFILE']['B'],r['tail'],r['K'])['conditional_tail_log_probability']-source['B'])<=1e-8
                        z={k:r[k] for k in ('source_index','locus','page','group','fold','tail','K','observed_glyphs')};z.update(source_path=p,source_sha256=manifest[p],mapped_tail=newtail,original_A_log_probability=identitylp,mapped_A_log_probability=mappedlp,original_FULL_components=source,analysis_role='train',target_class_supplied=False);path=f'{out}/{view}/fold{j}/prediction_{r["source_index"]}.json.gz'
                        if audit:saved=gz(path);near_tree(z,saved);maxline=max(maxline,abs(mappedlp-saved['mapped_A_log_probability']))
                        else:write(path,z,True)
                        groups.setdefault(r['group'],[]).append(z);done+=1;viewdone+=1;factor+=2*(len(r['tail'])+1)
                        if done%25==0:budget()
                    for g,rs in sorted(groups.items()):
                        common=(oracle_count if audit else count_log)([r['K'] for r in rs],f['mu']);mix=integrated if audit else mixtures;full=common+mix([r['original_FULL_components'] for r in rs],f['prior_A'])['GROUP_STYLE'];renamed=common+mix([dict(A=r['original_A_log_probability'],B=r['mapped_A_log_probability']) for r in rs],f['prior_A'])['GROUP_STYLE'];one=common+math.fsum(r['original_A_log_probability'] for r in rs);lps=dict(FULL=full,RENAMED_A=renamed,ONE_A=one);gains=dict(FULL_over_RENAMED=(full-renamed)/math.log(2),RENAMED_over_ONE_A=(renamed-one)/math.log(2));z=dict(group=g,fold=j,lines=len(rs),source_indices=[r['source_index'] for r in rs],observed_glyphs=sum(r['observed_glyphs'] for r in rs),full_group_log_probabilities=lps,common_count_log_probability=common,gain_bits=gains);path=f'{out}/{view}/group_{g}.json'
                        if audit:saved=load(path);near_tree(z,saved);maxgroup=max(maxgroup,*[abs(gains[c]-saved['gain_bits'][c]) for c in CONTRASTS])
                        else:write(path,z)
                        gs.append(z)
                    print('audit' if audit else 'producer','query',view,j,done,round(time.monotonic()-start,2),flush=True)
                assert viewdone=={'ZL_EVA':682,'IT_EVA':1575}[view] and len(gs)=={'ZL_EVA':43,'IT_EVA':45}[view];gs.sort(key=lambda g:g['group']);b=resample(gs,1154000+vi,audit);path=f'{out}/{view}/bootstrap.json'
                if audit:near_tree(b,load(path))
                else:write(path,b)
                configs.append(dict(configuration=view,lines=viewdone,groups=len(gs),summaries=b['summaries']))
            outcome=decision([c['summaries'] for c in configs])
        s=dict(outcome=outcome,configurations=configs,new_profile_fit=False,new_maps_fitted=10,global_optimum_certified=False);receipt=dict(outcome=outcome,seconds=time.monotonic()-start,fit_cells=nfit,lines=done,scored_A_event_factors_including_arrivals=factor,max_fit_residual=maxfit,max_line_residual=maxline,max_group_residual=maxgroup,no_protected_or_teacher_reads=True)
        if audit:near_tree(s,load(f'{out}/summary.json'));write('results/E1154/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',s);write(f'{out}/complete.json',receipt);budget();write('results/E1154/production_output_freeze.json',dict(bindings={x.relative_to(R).as_posix():sha(x.relative_to(R)) for x in (R/out).rglob('*') if x.is_file()}))
        print('E1154auditPASS' if audit else 'E1154complete',outcome,flush=True)
    except BaseException as e:
        write('results/E1154/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,fit_cells=nfit,lines=done));raise
if __name__=='__main__':run(audit='--audit' in sys.argv)
