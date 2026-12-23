"""New complete budgeted models: prediction plus all required fresh B/C/Dcohorts."""
import sys,time,math,random
from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1169_io import *
from src.statistics.word_budget_sampling import ConditionalWordSampler,draw_k,BudgetCensor
from tools.E1131_sampling_oracle import SamplingOracle
from src.statistics.budgeted_local_reinforcement import Writer
from tools.budgeted_reinforcement_oracle import Writer as OtherWriter
from src.statistics import reinforcement_evaluation as ev
from src.statistics.persistent_profiles import mixtures
from tools.E1142_profile_oracle import integrated
from src.statistics.profile_joint_generation import count_log
from tools.E1144_oracle import count_log as other_count
CORE=('source_index','locus','page','group','fold')

def seeds(vi,fold,rep):return tuple(base+1000000*vi+1000*fold+rep for base in (1169000,1269000,1369000))

def common_draws(rng,groups,mu,prior,progress):
    out={};progress['common_draws']=out
    for group,ids in sorted(groups.items()):
        assert all(set(r)==set(CORE) for r in ids),'No actual query count/glyph/prefix in generator templates'
        lam=float(rng.gamma(2.,float(F(mu))/2));entry=dict(lambda_draw=lam,K=[],group_class=None);out[group]=entry
        for _ in ids:entry['K'].append(draw_k(rng,float(F(mu)),lam)[1])
        entry['group_class']='A' if rng.random()<float(F(prior)) else 'B'
    return out

def run(audit=False):
    start=time.monotonic();reg=authorize();out='results/E1169/v1';phase='auditor' if audit else 'producer'
    if audit:
        assert not (R/'results/E1169/audit.json').exists() and not (R/'results/E1169/original_audit_failure.json').exists();check(load('results/E1169/production_output_freeze.json')['bindings'])
    else:(R/out).mkdir(parents=True,exist_ok=False)
    active=None;predicted=0;generated=0;packets=0;groups_done=0;max_pred=0.;max_group=0.;max_sample=0.;max_norm=0.;max_row=0.;max_branch=0.;configs=[]
    def budget():assert time.monotonic()-start<900 and sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())<128*1024**2,'Frozen phase/output cap'
    def output(path,value,compressed=False):
        if audit:ev.near(value,gz(path) if compressed else load(path))
        else:write(path,value,compressed)
    try:
        split=load('data/metadata/folio_split.json');bundle=models();frames={}
        for view in ('ZL_EVA','IT_EVA'):
            rows=ev.frame(source(out,phase,view,reg),split,reg['fit_groups'],view);frames[view]=rows;output(f'{out}/{view}/frame.json.gz',rows,True);budget()
        assert sum(sum(r['K'] for r in rows) for rows in frames.values())==19933
        for vi,view in enumerate(('ZL_EVA','IT_EVA')):
            rows=frames[view];actual=defaultdict(list)
            for r in rows:actual[r['group']].append(r['line'])
            observed=ev.stats(actual,audit);output(f'{out}/{view}/observed.json',observed)
            gen={mode:[defaultdict(list) for _ in range(39)] for mode in ev.MODELS};scored=[]
            for f in bundle[view]:
                fold=f['fold'];engines={c:(SamplingOracle(f['profiles'][c],start+900) if audit else ConditionalWordSampler(f['profiles'][c])) for c in ('A','B')}
                expected=tuple(f['kernels']['models']['FULL_PROFILE']['A']['glyphs']);assert all(tuple(e.gs)==expected for e in engines.values())
                writers={mode:{c:(OtherWriter if audit else Writer)(e,mode) for c,e in engines.items()} for mode in ev.MODELS};foldrows=[r for r in rows if r['fold']==fold];groups={g:[{k:r[k] for k in CORE} for r in foldrows if r['group']==g] for g in sorted({r['group'] for r in foldrows})}
                for group in groups:
                    rs=[r for r in foldrows if r['group']==group];ledger=[];terms={mode:{c:[] for c in ('A','B')} for mode in ('STATIC',*ev.MODELS)};active=dict(stage='prediction',configuration=view,fold=fold,group=group,records=ledger)
                    for r in rs:
                        item=dict(**{k:r[k] for k in CORE},K=r['K'],glyphs=r['glyphs'],classes={})
                        for c,e in engines.items():
                            static=e.direct(r['line'],r['K']) if audit else e.log_probability(r['line'],r['K']);record=dict(STATIC=dict(conditional_log_probability=static));terms['STATIC'][c].append(static)
                            d=abs(e.word_log(r['K'])-f['kernels']['models']['FULL_PROFILE'][c]['word_count_log_probabilities'][r['K']]);assert d<=1e-8;max_norm=max(max_norm,d)
                            for mode in ev.MODELS:
                                x=writers[mode][c].score(r['line'],r['K']);assert x['line']==r['line'];record[mode]={k:v for k,v in x.items() if k!='line'};terms[mode][c].append(x['conditional_log_probability']);max_row=max(max_row,x['max_row_mass_residual']);max_branch=max(max_branch,x['max_branch_mass_residual'])
                            after=e.direct(r['line'],r['K']) if audit else e.log_probability(r['line'],r['K']);assert static==after,'No baseline mutation from scoring'
                            item['classes'][c]=record;predicted+=3
                        ledger.append(item)
                        if len(ledger)%25==0:budget()
                    totals={m:{c:math.fsum(vs) for c,vs in cs.items()} for m,cs in terms.items()};counts=(other_count if audit else count_log)([r['K'] for r in rs],f['mu']);lps={m:counts+(integrated if audit else mixtures)([s],f['prior_A'])['GROUP_STYLE'] for m,s in totals.items()};gain={key:(lps[key.split('_over_')[0]]-lps[key.split('_over_')[1]])/math.log(2) for key in ev.CONTRASTS}
                    record=dict(group=group,fold=fold,lines=len(rs),words=sum(r['K'] for r in rs),glyphs=sum(r['glyphs'] for r in rs),class_log_probabilities=totals,common_count_log_probability=counts,full_group_log_probabilities=lps,gains_bits=gain,line_records=ledger);path=f'{out}/{view}/prediction_group_{group}.json.gz'
                    if audit:
                        saved=gz(path);ev.near(record,saved);max_group=max(max_group,*[abs(gain[k]-saved['gains_bits'][k]) for k in ev.CONTRASTS]);max_pred=max(max_pred,*[abs(a['classes'][c][m]['conditional_log_probability']-b['classes'][c][m]['conditional_log_probability']) for a,b in zip(ledger,saved['line_records']) for c in ('A','B') for m in ('STATIC',*ev.MODELS)])
                    else:write(path,record,True)
                    scored.append({k:v for k,v in record.items() if k!='line_records'});groups_done+=1;active=None;budget()
                for rep in range(39):
                    ss=seeds(vi,fold,rep);crng=np.random.Generator(np.random.PCG64(ss[0]));active=dict(stage='generation_counts',configuration=view,fold=fold,rep=rep,seeds=ss)
                    common=common_draws(crng,groups,f['mu'],f['prior_A'],active);record=dict(configuration=view,fold=fold,rep=rep,seeds=list(ss),common=common,common_rng_after=crng.bit_generator.state,models={});active=record
                    path=f'{out}/{view}/fold{fold}/cohort_{rep}.json.gz';saved=gz(path) if audit else None
                    if audit:assert saved['common']==common and saved['seeds']==list(ss) and saved['common_rng_after']==record['common_rng_after']
                    for mi,mode in enumerate(ev.MODELS):
                        rng=np.random.Generator(np.random.PCG64(ss[mi+1]));entries={};record['models'][mode]=dict(groups=entries)
                        for group,ids in groups.items():
                            cls=common[group]['group_class'];rs=[];entry=dict(group_class=cls,rng_before=rng.bit_generator.state,records=rs);entries[group]=entry
                            for j,(identity,k) in enumerate(zip(ids,common[group]['K'])):
                                before=rng.bit_generator.state;record['current']=dict(model=mode,identity=identity,K=k,group_class=cls,rng_before=before);x=writers[mode][cls].sample(rng,k);score=writers[mode][cls].score(x['line'],k);d=abs(x['conditional_log_probability']-score['conditional_log_probability']);assert d<=1e-8;max_sample=max(max_sample,d);max_row=max(max_row,x['max_row_mass_residual']);max_branch=max(max_branch,x['max_branch_mass_residual'])
                                item=dict(**identity,K=k,group_class=cls,rng_before=before,rng_after=rng.bit_generator.state,sample=x,rescored_conditional_log_probability=score['conditional_log_probability'])
                                if audit:
                                    old=saved['models'][mode]['groups'][group]['records'][j];ev.near(item,old);assert item['rng_before']==old['rng_before'] and item['rng_after']==old['rng_after'] and x['line']==old['sample']['line']
                                rs.append(item);gen[mode][rep][group].append(x['line']);generated+=1
                                if generated%100==0:budget()
                            entry['rng_after']=rng.bit_generator.state
                        record['models'][mode]['rng_after']=rng.bit_generator.state
                    record.pop('current',None)
                    if audit:ev.near(record,saved)
                    else:write(path,record,True)
                    packets+=1;active=None;budget()
                print(phase,view,fold,'predictiongroups',groups_done,'generated',generated,round(time.monotonic()-start,2),flush=True)
            scored.sort(key=lambda r:r['group']);b=ev.bootstrap(scored,11690000+vi,audit);output(f'{out}/{view}/prediction_bootstrap.json',b)
            generation={};allstats={}
            for mode in ev.MODELS:
                stats=[]
                for rep,cohort in enumerate(gen[mode]):
                    assert {g:len(ls) for g,ls in cohort.items()}=={g:len(ls) for g,ls in actual.items()};s=ev.stats(cohort,audit);output(f'{out}/{view}/{mode}_cohort_{rep}_statistics.json',s);stats.append(s);budget()
                generation[mode]=ev.compare(observed,stats);allstats[mode]=stats
            for rep in range(39):
                a,z=[allstats[m][rep]['C']['groups'] for m in ev.MODELS]
                assert all(all(x[k]==y[k] for k in ('group','lines','words','all_pairs')) for x,y in zip(a,z)),'Fresh paired count opportunities'
            config=dict(configuration=view,prediction=b['summary'],generation=generation,lines=len(rows),groups=len(actual));output(f'{out}/{view}/summary.json',config);configs.append(config)
        assert predicted==13542 and generated==176046 and packets==390 and groups_done==88
        outcome=ev.decision(configs);summary=dict(outcome=outcome,configurations=configs,newfit=False,complete_counts_firstwords_letters_lengths_charged=True,no_supplied_prefix=True,old_E1138_result_unchanged=True)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,predicted_class_model_lines=predicted,generated_model_lines=generated,cohort_packets=packets,prediction_groups=groups_done,max_prediction_log_residual=max_pred,max_group_gain_bits_residual=max_group,max_sample_rescore_log_residual=max_sample,max_baseline_count_normalizer_residual=max_norm,max_row_mass_residual=max_row,max_branch_mass_residual=max_branch,new_frame_passes_per_file=1)
        if audit:ev.near(summary,load(f'{out}/summary.json'));write('results/E1169/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1169/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/out).rglob('*') if p.is_file()}))
        print('E1169auditPASS' if audit else 'E1169complete',outcome,flush=True)
    except BaseException as e:
        if active:write(f'results/E1169/{phase}_original_active_partial.json.gz',active,True)
        outcome='UNASSESSABLE_CENSOR' if isinstance(e,BudgetCensor) else ('UNASSESSABLE_BOUNDARY_SUPPORT' if isinstance(e,ev.BoundarySupport) else 'ORIGINAL_FAILURE')
        write('results/E1169/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(outcome=outcome,type=type(e).__name__,message=str(e),censor=e.record() if isinstance(e,BudgetCensor) else None,original_partial=True,predicted=predicted,generated=generated,completed_packets=packets,unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
