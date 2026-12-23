"""Other-fold fitted independent word-part composition versus intact pairing."""
import sys,time,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1165_io import *
from src.statistics import binary_word_recombination as prod
from tools import binary_recombination_oracle as other
from src.statistics.full_line_carry import frame
from tools.E1153_oracle import frame as oracle_frame
from src.statistics.wholeword_cache import WordKernel
from tools.E1133_word_oracle import WordOracle
from src.statistics.persistent_profiles import mixtures
from tools.E1142_profile_oracle import integrated
from src.statistics.profile_joint_generation import count_log
from tools.E1144_oracle import count_log as oracle_count
from tools.audit_E1141 import near_tree,quantile

def clean(v):return None if v==-math.inf else v

def audit_bootstrap(gs,seed):
    ix=np.random.Generator(np.random.PCG64(seed)).integers(0,len(gs),size=(2000,len(gs)));ds={};s={}
    for c in prod.CONTRASTS:
        vs=[g['gains_bits'][c]/g['glyphs'] for g in gs];values=[math.fsum(vs[i] for i in row)/len(gs) for row in ix];ds[c]=values;s[c]=dict(mean=math.fsum(vs)/len(vs),negative_groups=sum(v<0 for v in vs),pooled=math.fsum(g['gains_bits'][c] for g in gs)/sum(g['glyphs'] for g in gs),low=quantile(values,.025),high=quantile(values,.975))
    return dict(summary=s,indices=ix.tolist(),draws=ds)

def run(audit=False):
    start=time.monotonic();reg=authorize();out='results/E1165/v1';phase='auditor' if audit else 'producer';engine=other if audit else prod
    if audit:
        assert not (R/'results/E1165/audit.json').exists() and not (R/'results/E1165/original_audit_failure.json').exists();check(load('results/E1165/production_output_freeze.json')['bindings'])
    else:(R/out).mkdir(parents=True,exist_ok=False)
    completed=0;wordsdone=0;coeffwork=0;maxword=0.;maxgroup=0.;maxtelescope=0.;maxnormal=0.;active=None
    def budget():
        assert time.monotonic()-start<900 and coeffwork<=250000000 and sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())<128*1024**2,'Frozen phase/resource cap'
    try:
        split=load('data/metadata/folio_split.json');bundle=models();frames={};readies=[]
        for view in ('ZL_EVA','IT_EVA'):
            packet=source(out,phase,view,reg);rows,_=(oracle_frame if audit else frame)(packet,split);del packet
            ready=dict(configuration=view,lines=len(rows),groups=len({r['group'] for r in rows}),words=sum(r['K'] for r in rows));ready['ready']=ready['lines']>=100 and ready['groups']=={'ZL_EVA':43,'IT_EVA':45}[view]
            for row in rows:
                assert row['group'] not in reg['fit_groups'][view][str(row['fold'])] and 3<=row['K']<=64 and len(row['line'])<=4096 and all(len(w)<=64 for w in row['line'].split(' '))
            frames[view]=rows;readies.append(ready);path=f'{out}/{view}/frame.json.gz'
            if audit:near_tree(rows,gz(path))
            else:write(path,rows,True)
        if audit:near_tree(readies,load(f'{out}/readiness.json'))
        else:write(f'{out}/readiness.json',readies)
        assert sum(x['lines'] for x in readies)==2257 and sum(x['groups'] for x in readies)==88 and sum(x['words'] for x in readies)==19933,'Preserve complete original scope before effects'
        configs=[]
        fitted={};fitreadies=[]
        for view in ('ZL_EVA','IT_EVA'):
            for f in bundle[view]:
                fold=f['fold'];allowed=reg['fit_groups'][view][str(fold)];counts,ids=engine.fitting_counts(frames[view],allowed,fold);mem=engine.PartModel(counts);fitted[view,fold]=mem
                ready=dict(configuration=view,fold=fold,eligible_parents=mem.n,eligible_types=len(mem.snapshot()['counts']),novel_recombination_witness=mem.novelty(),ready=mem.ready());fitreadies.append(ready)
                record=dict(table=mem.snapshot(),all_parent_counts=dict(sorted(counts.items())),fit_memberships=ids,declared_fit_groups=allowed,readiness=ready);path=f'{out}/{view}/fit_fold{fold}.json.gz'
                if audit:assert record==gz(path),'Exact fitted integers/marginals/memberships'
                else:write(path,record,True)
                budget()
        if not all(r['ready'] for r in readies+fitreadies):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,view in enumerate(('ZL_EVA','IT_EVA')):
                gs=[]
                for f in bundle[view]:
                    fold=f['fold'];kernels={c:(WordOracle(f['profiles'][c],start+900) if audit else WordKernel(f['profiles'][c])) for c in ('A','B')};alphabet=tuple(f['kernels']['models']['FULL_PROFILE']['A']['glyphs']);assert all(tuple(kernels[c].h.gs if audit else kernels[c].engine.gs)==alphabet for c in ('A','B'))
                    for group in sorted({r['group'] for r in frames[view] if r['fold']==fold}):
                        rows=sorted([r for r in frames[view] if r['group']==group],key=lambda r:r['source_index']);mem=fitted[view,fold];rates={m:{c:engine.IntegratedRate() for c in ('A','B')} for m in ('RECOMB','COPY')};base_terms={c:[] for c in ('A','B')};ledger=[];support=dict(unsupported_first=0,intact_fit=0,novel_recombination=0,zero_recombination=0);active=dict(configuration=view,group=group,word_records=ledger)
                        for row in rows:
                            ws=row['line'].split(' ');previous=None;line_terms={c:[] for c in ('A','B')}
                            for i,w in enumerate(ws):
                                m=len(ws)-i;q=mem.score(w);copy=mem.copy_log(w);parts={}
                                if q is None:support['unsupported_first']+=1
                                elif q['exact_copy_prior_count']:support['intact_fit']+=1
                                elif q['raw_recomb_probability']>0:support['novel_recombination']+=1
                                else:support['zero_recombination']+=1
                                for c,k in kernels.items():
                                    base=k.word_log(w,m,previous);first=engine.first_log(k,w,m,previous);ed=base if q is None else first+q['conditional_remainder_log_probability'];cp=base if copy is None else first+copy;base_terms[c].append(base);line_terms[c].append(base)
                                    if q is not None:
                                        for model,ratio in [('RECOMB',ed-base),('COPY',cp-base)]:
                                            rate=rates[model][c];coeffwork+=rate.n+2;assert coeffwork<=250000000;rate.add(ratio)
                                    parts[c]=dict(base_log_probability=base,first_log_probability=first,recomb_log_probability=clean(ed),copy_log_probability=clean(cp),copy_base_fallback=copy is None)
                                ledger.append(dict(**{k:row[k] for k in ('source_index','locus','page','group','fold')},index=i,word=w,remaining_words=m,previous_last=previous,fitting_parent_words=mem.n,proposal=None if q is None else {k:(clean(v) if isinstance(v,float) else v) for k,v in q.items()},classes=parts));previous=w[-1];wordsdone+=1
                                if wordsdone%100==0:budget()
                            for c,k in kernels.items():
                                h=k.h if audit else k.engine;normal=h.word_log(row['K']);d=abs(normal-f['kernels']['models']['FULL_PROFILE'][c]['word_count_log_probabilities'][row['K']]);maxnormal=max(maxnormal,d);assert d<=1e-8
                                direct=h.direct(row['line'],row['K']) if audit else h.log_probability(row['line'],row['K']);d=abs(math.fsum(line_terms[c])-direct);maxtelescope=max(maxtelescope,d);assert d<=1e-8
                        components={c:math.fsum(vs) for c,vs in base_terms.items()};increments={m:{c:rates[m][c].log_integral() for c in ('A','B')} for m in ('RECOMB','COPY')};count=(oracle_count if audit else count_log)([r['K'] for r in rows],f['mu']);lp={}
                        for model in ('FULL','RECOMB','COPY'):
                            terms={c:components[c]+(0 if model=='FULL' else increments[model][c]) for c in ('A','B')};lp[model]=count+(integrated if audit else mixtures)([terms],f['prior_A'])['GROUP_STYLE']
                        gains={a+'_over_'+b:(lp[a]-lp[b])/math.log(2) for a,b in [('RECOMB','FULL'),('RECOMB','COPY'),('COPY','FULL')]};z=dict(group=group,fold=fold,lines=len(rows),words=sum(r['K'] for r in rows),glyphs=sum(r['glyphs'] for r in rows),source_indices=[r['source_index'] for r in rows],common_count_log_probability=count,base_class_log_probabilities=components,integrated_rate_increments=increments,rate_factors={m:{c:r.n for c,r in rr.items()} for m,rr in rates.items()},full_group_log_probabilities=lp,gains_bits=gains,support=support,word_records=ledger);path=f'{out}/{view}/group_{group}.json.gz'
                        if audit:
                            saved=gz(path);near_tree(z,saved);maxgroup=max(maxgroup,*[abs(gains[c]-saved['gains_bits'][c]) for c in gains]);maxword=max(maxword,*[abs(x['classes'][c][field]-y['classes'][c][field]) for x,y in zip(ledger,saved['word_records']) for c in ('A','B') for field in ('base_log_probability','first_log_probability','recomb_log_probability','copy_log_probability') if x['classes'][c][field] is not None])
                        else:write(path,z,True)
                        gs.append({k:v for k,v in z.items() if k!='word_records'});completed+=1;active=None;budget()
                    print(phase,view,fold,'groups',completed,'words',wordsdone,round(time.monotonic()-start,2),flush=True)
                gs.sort(key=lambda g:g['group']);b=(audit_bootstrap if audit else prod.bootstrap)(gs,1165000+vi);path=f'{out}/{view}/bootstrap.json'
                if audit:near_tree(b,load(path))
                else:write(path,b)
                configs.append(dict(configuration=view,summary=b['summary'],groups=len(gs),support={k:sum(g['support'][k] for g in gs) for k in gs[0]['support']}))
            outcome=prod.decision(configs)
        summary=dict(outcome=outcome,configurations=configs,readiness=readies,fit_readiness=fitreadies,new_part_tables_fit=True,old_profiles_and_priors_immutable=True,first_glyph_match_conditional_on_class_history_K=True,complete_words_and_counts_charged=True);receipt=dict(outcome=outcome,seconds=time.monotonic()-start,groups=completed,words=wordsdone,coefficient_updates=coeffwork,max_word_residual=maxword,max_group_gain_residual=maxgroup,max_telescoping_residual=maxtelescope,max_count_normalizer_residual=maxnormal,source_passes_per_file_phase=1)
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1165/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1165/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/out).rglob('*') if p.is_file()}))
        print('E1165auditPASS' if audit else 'E1165complete',outcome,flush=True)
    except BaseException as e:
        if active:write(f'results/E1165/{phase}_original_active_partial.json.gz',active,True)
        write('results/E1165/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,groups=completed,words=wordsdone,unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
