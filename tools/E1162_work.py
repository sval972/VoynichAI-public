"""Single derived-frame producer/auditor, both uncertain-gap count observations."""
import sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1162_io import *
from src.statistics import uncertain_line_counts as u
from src.statistics.count_cohort_calibration import score
from tools.E1160_oracle import score as other_score
from tools.audit_E1141 import near_tree

def run(audit=False):
    start=time.monotonic();reg=authorize();out='results/E1162/v1';phase='auditor' if audit else 'producer'
    if audit:
        assert not (R/'results/E1162/audit.json').exists() and not (R/'results/E1162/original_audit_failure.json').exists();assert not load(f'{out}/complete.json')['outcome'].startswith('UNASSESSABLE');check(load('results/E1162/production_output_freeze.json')['bindings'])
    else:(R/out).mkdir(parents=True,exist_ok=False)
    configs=[];done=0;maxpoint=0.;maxleaf=0.;previous_indices=None
    def budget():assert time.monotonic()-start<300 and sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())<32*1024**2,'Frozen phase/output cap'
    try:
        packet=source(out,phase,reg);frame=u.project(packet,reg['scope'],load('data/metadata/folio_split.json'),audit);del packet;path=f'{out}/paired_count_frame.json.gz'
        if audit:near_tree(frame,gz(path))
        else:write(path,frame,True)
        budget()
        if not frame['readiness']['ready']:outcome='UNASSESSABLE_SUPPORT'
        else:
            mus=reg['mu_by_fold']
            for policy in u.POLICIES:
                groups=u.aggregate(frame['rows'][policy],mus,audit);path=f'{out}/{policy}/count_groups.json'
                if audit:
                    saved=load(path);near_tree(groups,saved);maxleaf=max(maxleaf,*[abs(x['old_count_log_probability']-y['old_count_log_probability']) for x,y in zip(groups,saved)])
                else:write(path,groups)
                point=(other_score if audit else score)(groups,mus);b=u.bootstrap(groups,mus,1162000,audit,budget)
                if previous_indices is not None:assert b['indices']==previous_indices,'Same paired physical-group draws across policies'
                previous_indices=b['indices'];path=f'{out}/{policy}/bootstrap.json'
                if audit:near_tree(b,load(path));saved=load(f'{out}/{policy}/point.json');near_tree(point,saved);maxpoint=max(maxpoint,abs(point['pooled_bits_per_line']-saved['pooled_bits_per_line']))
                else:write(path,b);write(f'{out}/{policy}/point.json',point)
                configs.append(dict(policy=policy,point=point,range=b['range']));done+=len(groups);budget();print(phase,policy,'groups',done,round(time.monotonic()-start,2),flush=True)
            outcome=u.decision(configs)
        summary=dict(outcome=outcome,policies=configs,readiness=frame['readiness'],newfit=False,different_population_from_strict=True,source_token_strings_decoded_but_unused_for_glyph_features=True,paired_group_indices_identical=True);receipt=dict(outcome=outcome,seconds=time.monotonic()-start,groups_across_policies=done,pairs=frame['readiness']['pairs'],excluded=len(frame['excluded']),max_pooled_score_residual=maxpoint,max_leaf_count_log_residual=maxleaf,source_passes=1)
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1162/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1162/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/out).rglob('*') if p.is_file()}))
        print('E1162auditPASS' if audit else 'E1162complete',outcome,flush=True)
    except BaseException as e:
        write('results/E1162/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,groups_across_policies=done,unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
