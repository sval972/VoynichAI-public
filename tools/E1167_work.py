"""Exact exploratory source accounting, never a matched-subset adequacy test."""
import sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1167_io import *
from src.statistics import witness_gap_accounting as u

def run(audit=False):
    start=time.monotonic();reg=authorize();out='results/E1167/v1';phase='auditor' if audit else 'producer'
    if audit:
        assert not (R/'results/E1167/audit.json').exists() and not (R/'results/E1167/original_audit_failure.json').exists();check(load('results/E1167/production_output_freeze.json')['bindings'])
    else:(R/out).mkdir(parents=True,exist_ok=False)
    reader=None
    def budget():assert time.monotonic()-start<300 and sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())<32*1024**2
    try:
        reader=Reader(out,phase,reg);split=load('data/metadata/folio_split.json');frames=[]
        for vi,view in enumerate(('ZL_EVA','IT_EVA')):
            samples=reader.read(f'results/E1166/v1/{view}/sampled_support_frame.json.gz');original=reader.read(f'results/E1166/v1/{view}/observed_line_statistics.json.gz')
            frames.append(u.validate(samples,original,split,(682,43) if vi==0 else (1575,45)));budget()
        ready=u.readiness(*frames);path=f'{out}/readiness.json'
        if audit:assert ready==load(path)
        else:write(path,ready)
        if not ready['ready']:outcome='UNASSESSABLE_MATCH_SUPPORT';summary=dict(outcome=outcome,readiness=ready,effect_accounting_absent=True)
        else:
            tables=[u.calculate(frame,audit) for frame in frames]
            for view,rows in zip(('ZL_EVA','IT_EVA'),tables):
                result=u.encode(rows);path=f'{out}/{view}/line_reference_gaps.json.gz'
                if audit:assert result==gz(path),'Exact individual mean gaps and original weights'
                else:write(path,result,True)
            result=u.encode(u.decompose(*tables,audit));path=f'{out}/accounting.json.gz'
            if audit:assert result==gz(path),'Exact all four components/per-locus ledger/proof'
            else:write(path,result,True)
            outcome='EXACT_EXPLORATORY_ACCOUNTING_COMPLETE';summary=dict(outcome=outcome,readiness=ready,**{k:v for k,v in result.items() if k!='ledger'},old_median_envelopes_and_flags_unchanged=True,no_counterfactual_imputation=True)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,named_sources_read=len(reader.seen),lines=2257)
        if audit:assert summary==load(f'{out}/summary.json');write('results/E1167/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1167/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/out).rglob('*') if p.is_file()}))
        print('E1167auditPASS' if audit else 'E1167complete',outcome,flush=True)
    except BaseException as e:
        write('results/E1167/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,source_payloads_read=[] if reader is None else sorted(reader.seen),unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
