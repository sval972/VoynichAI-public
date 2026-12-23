"""D-only analysis of existing Euler-class cohorts, no original source reopening."""
import sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1166_io import *
from src.statistics import local_composition_position as u
from tools.audit_E1141 import near_tree

def run(audit=False):
    start=time.monotonic();reg=authorize();out='results/E1166/v1';phase='auditor' if audit else 'producer'
    if audit:
        assert not (R/'results/E1166/audit.json').exists() and not (R/'results/E1166/original_audit_failure.json').exists()
        check(load('results/E1166/production_output_freeze.json')['bindings'])
    else:(R/out).mkdir(parents=True,exist_ok=False)
    reader=None;count=0;frames={};readies=[];configs=[]
    def budget():assert time.monotonic()-start<300 and sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())<32*1024**2,'Frozen phase/output cap'
    try:
        reader=Reader(out,phase,reg);split=load('data/metadata/folio_split.json')
        for vi,view in enumerate(('ZL_EVA','IT_EVA')):
            raw=reader.read(f'results/E1165/v1/{view}/frame.json.gz');index={};loci=set()
            for r in raw:
                assert r['source_index'] not in index and r['locus'] not in loci;loci.add(r['locus'])
                identity=u.admit(r,split)
                index[r['source_index']]=dict(identity=identity,original=r['line'],samples=[None]*39,provenance=None)
            assert len(index)==(682 if vi==0 else 1575) and len({r['identity']['group'] for r in index.values()})==(43 if vi==0 else 45)
            for fold in range(5):
                wanted={i for i,r in index.items() if r['identity']['fold']==fold}
                for rep in range(39):
                    packet=reader.read(f'results/E1137/v1/{view}/fold{fold}/cohort_{rep}.json.gz')
                    assert packet['configuration']==view and packet['fold']==fold and packet['rep']==rep and packet['seed']==1137000+1000000*vi+1000*fold+rep and packet['conditional_local_composition'] is True
                    seen=set()
                    for s in packet['records']:
                        i=s['source_index'];assert i in wanted and i not in seen;seen.add(i);row=index[i]
                        assert all(s[k]==v for k,v in row['identity'].items())
                        provenance=dict(n_gaps=s['n_gaps'],old_bindings=s['bindings'])
                        if row['provenance'] is None:row['provenance']=provenance
                        else:assert row['provenance']==provenance
                        row['samples'][rep]=u.validate(row['original'],s['line'],audit);count+=1
                    assert seen==wanted;del packet;budget()
                print(phase,view,'fold',fold,'surrogates',count,round(time.monotonic()-start,2),flush=True)
            rows=[dict(**r['identity'],samples=r['samples'],provenance=r['provenance']) for _,r in sorted(index.items())]
            assert all(len(r['samples'])==39 and None not in r['samples'] for r in rows)
            ready=dict(configuration=view,**u.support(rows));readies.append(ready)
            frames[view]=(rows,index);path=f'{out}/{view}/sampled_support_frame.json.gz'
            if audit:assert dict(rows=rows,readiness=ready)==gz(path),'Exact all surrogate measurements/support/identities'
            else:write(path,dict(rows=rows,readiness=ready),True)
            budget()
        assert count==88023 and len(reader.seen)==392
        if not all(r['ready'] for r in readies):outcome='UNASSESSABLE_POSITION_SUPPORT'
        else:
            for view,(rows,index) in frames.items():
                for r in rows:r['observed']=u.measure(index[r['source_index']]['original'],audit)
                original_measures=[dict(**{k:r[k] for k in ('source_index','locus','page','group','fold')},observed=r['observed']) for r in rows];measure_path=f'{out}/{view}/observed_line_statistics.json.gz'
                if audit:assert original_measures==gz(measure_path),'Exact original per-line integer statistics'
                else:write(measure_path,original_measures,True)
                observed=u.aggregate(rows,audit=audit);cohorts=[u.aggregate(rows,rep,audit) for rep in range(39)];comparison=u.compare(observed,cohorts,audit)
                path=f'{out}/{view}/position.json';result=dict(observed=observed,cohorts=cohorts,comparison=comparison)
                if audit:near_tree(result,load(path))
                else:write(path,result)
                configs.append(dict(configuration=view,**comparison));budget()
            outcome=u.decision(configs)
        summary=dict(outcome=outcome,configurations=configs,readiness=readies,old_C_outcome_unchanged=True,conditional_local_composition=True,new_generation_or_fit=False)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,named_source_payloads_read=len(reader.seen),decoded_bytes=reader.total,surrogate_lines=count,original_lines=2257)
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1166/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget()
            write('results/E1166/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/out).rglob('*') if p.is_file()}))
        print('E1166auditPASS' if audit else 'E1166complete',outcome,flush=True)
    except BaseException as e:
        write('results/E1166/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,surrogate_lines=count,source_payloads_read=[] if reader is None else sorted(reader.seen),unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
