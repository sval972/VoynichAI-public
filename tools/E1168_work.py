"""New uncertain-gap local position study, qualified sampler/oracle reused."""
import sys,time,random,json,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1168_io import *
from src.statistics import uncertain_local_position as u
from src.statistics import local_composition_position as pos
from src.statistics.local_typeclass import LocalTypeclass
from tools.E1137_typeclass_oracle import TypeOracle
from tools.audit_E1141 import near_tree
CORE=('source_index','locus','page','group','fold','policy','analysis_role')

def run(audit=False):
    start=time.monotonic();reg=authorize();out='results/E1168/v1';phase='auditor' if audit else 'producer'
    if audit:
        assert not (R/'results/E1168/audit.json').exists() and not (R/'results/E1168/original_audit_failure.json').exists();check(load('results/E1168/production_output_freeze.json')['bindings'])
    else:(R/out).mkdir(parents=True,exist_ok=False)
    count=0;classcount=0;packets=0;active=None;frames={};readies=[];configs=[]
    def budget():assert time.monotonic()-start<900 and sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())<128*1024**2,'Frozen phase/output cap'
    try:
        packet=source(out,phase,reg);frame=u.project(packet,reg['scope'],load('data/metadata/folio_split.json'),audit);del packet
        path=f'{out}/paired_frame.json.gz'
        if audit:assert frame==gz(path)
        else:write(path,frame,True)
        if not frame['readiness']['ready']:outcome='UNASSESSABLE_FRAME'
        else:
            for pi,policy in enumerate(u.POLICIES):
                rows=sorted(frame['rows'][policy],key=lambda r:r['source_index']);models={};ledger=[];matrix={r['source_index']:dict(**{k:r[k] for k in CORE},samples=[None]*39) for r in rows}
                for r in rows:
                    p=(TypeOracle if audit else LocalTypeclass)(r['line']);models[r['source_index']]=p
                    ledger.append(dict(**{k:r[k] for k in CORE},class_size=p.size,trees=p.trees,labelled_trails=p.labelled,parallel_lifts=p.lifts,conditional_log_probability=-math.log(p.size)));classcount+=1;budget()
                path=f'{out}/{policy}/classes.json.gz'
                if audit:assert ledger==gz(path),'Exact independent class sizes/trees/lifts'
                else:write(path,ledger,True)
                for fold in range(5):
                    target=[r for r in rows if r['fold']==fold]
                    for rep in range(39):
                        s=u.seed(pi,fold,rep);rng=random.Random(s);batch=[];active=dict(policy=policy,fold=fold,rep=rep,seed=s,records=batch)
                        path=f'{out}/{policy}/fold{fold}/cohort_{rep}.json.gz';stored=gz(path) if audit else None
                        if audit:assert stored['seed']==s and stored['policy']==policy and stored['fold']==fold and stored['rep']==rep and len(stored['records'])==len(target)
                        for j,r in enumerate(target):
                            active.update(current_source_index=r['source_index'],rng_before=rng.getstate());x=models[r['source_index']].sample(rng);m=pos.validate(r['line'],x['line'],audit)
                            record=dict(**{k:r[k] for k in CORE},**x,length_statistics=m)
                            if audit:assert record==stored['records'][j],'Exact independent path/length/identity replay'
                            batch.append(record);matrix[r['source_index']]['samples'][rep]=m;count+=1
                            if count%100==0:budget()
                        end=json.loads(json.dumps(rng.getstate()));record=dict(policy=policy,fold=fold,rep=rep,seed=s,records=batch,rng_state_after=end,conditional_local_composition=True)
                        if audit:assert record==stored
                        else:write(path,record,True)
                        packets+=1;active=None;budget()
                    print(phase,policy,'fold',fold,'samples',count,round(time.monotonic()-start,2),flush=True)
                samples=[matrix[r['source_index']] for r in rows];assert all(None not in r['samples'] for r in samples)
                ready=dict(policy=policy,**pos.support(samples));readies.append(ready);frames[policy]=(samples,rows);path=f'{out}/{policy}/sampled_position_frame.json.gz'
                if audit:assert dict(rows=samples,readiness=ready)==gz(path)
                else:write(path,dict(rows=samples,readiness=ready),True)
                budget()
            assert classcount==1050 and count==40950 and packets==390
            if not all(r['ready'] for r in readies):outcome='UNASSESSABLE_POSITION_SUPPORT'
            else:
                for policy,(samples,rows) in frames.items():
                    originals={r['source_index']:r for r in rows};original_measures=[]
                    for r in samples:
                        r['observed']=pos.measure(originals[r['source_index']]['line'],audit);original_measures.append(dict(**{k:r[k] for k in CORE},observed=r['observed']))
                    path=f'{out}/{policy}/observed_line_statistics.json.gz'
                    if audit:assert original_measures==gz(path)
                    else:write(path,original_measures,True)
                    observed=pos.aggregate(samples,audit=audit);cohorts=[pos.aggregate(samples,rep,audit) for rep in range(39)];comparison=pos.compare(observed,cohorts,audit);result=dict(observed=observed,cohorts=cohorts,comparison=comparison);path=f'{out}/{policy}/position.json'
                    if audit:near_tree(result,load(path))
                    else:write(path,result)
                    configs.append(dict(policy=policy,**comparison));budget()
                outcome=u.decision(configs)
        summary=dict(outcome=outcome,policies=configs,readiness=readies,source_readiness=frame['readiness'],strict_population_not_combined=True,old_results_unchanged=True,no_row_model_fit=True,new_conditional_cohorts=True)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,classes=classcount,surrogate_lines=count,packets=packets,source_passes=1,excluded_records=len(frame['excluded']))
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1168/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1168/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/out).rglob('*') if p.is_file()}))
        print('E1168auditPASS' if audit else 'E1168complete',outcome,flush=True)
    except BaseException as e:
        if active:write(f'results/E1168/{phase}_original_active_partial.json.gz',active,True)
        write('results/E1168/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,classes=classcount,surrogate_lines=count,completed_packets=packets,unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
