"""Independent exact integrated groupcount and charged complete-group audit."""
import sys,time,json,random
from pathlib import Path
from math import fsum
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import load,gz,sha
from tools.E1129_inputs import verify,records
from tools.E1129_extent_oracle import independent_score
from tools.audit_E1124 import close
MODELS=('INDEPENDENT','SHARED');COMPONENTS=('full','total','allocation')
def summary_independently(rows):
    groups=[]
    for r in sorted(rows,key=lambda r:r['group']):
        n=r['lines'];ng=r['glyphs'];s=r['score'];groups.append(dict(group=r['group'],fold=r['fold'],lines=n,glyphs=ng,gains={c:s['gains_bits'][c]/n for c in COMPONENTS},
            per_glyph_gains={c:s['gains_bits'][c]/ng for c in COMPONENTS},losses={m:s['losses_bits'][m]/n for m in MODELS}))
    n=sum(r['lines'] for r in rows);ng=sum(r['glyphs'] for r in rows);out=dict(lines=n,glyphs=ng,groups=groups,gains={},losses={m:dict(equal_group=fsum(g['losses'][m] for g in groups)/len(groups),pooled=fsum(r['score']['losses_bits'][m] for r in rows)/n) for m in MODELS})
    rng=random.Random(1129);draws={c:[] for c in COMPONENTS};residual=0.
    for _ in range(2000):
        indices=[rng.randrange(len(groups)) for _ in groups];means={c:fsum(groups[i]['gains'][c] for i in indices)/len(groups) for c in COMPONENTS};residual=max(residual,abs(means['full']-means['total']-means['allocation']))
        for c in COMPONENTS:draws[c].append(means[c])
    for c in COMPONENTS:
        vs=sorted(draws[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n,
            per_glyph_equal_group=fsum(g['per_glyph_gains'][c] for g in groups)/len(groups),per_glyph_pooled=fsum(r['score']['gains_bits'][c] for r in rows)/ng)
        for key,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[key]=vs[i]+(x-i)*(vs[i+1]-vs[i])
        out['gains'][c]=entry
    assert residual<=1e-9;out['max_bootstrap_accounting_residual']=residual;return out
def outcome_independently(summaries):
    values=[s['gains']['full'] for s in summaries]
    if all(v['equal_group']>.05 and v['low']>0 for v in values):return 'SHARED_JOINT_ADVANTAGE'
    if all(v['equal_group']<-.05 and v['high']<0 for v in values):return 'INDEPENDENT_JOINT_ADVANTAGE'
    return 'NO_JOINT_EXTENT_WINNER'
def main():
    start=time.monotonic();reg=load('data/metadata/E1129_preregistration.json');manifest=load('results/E1128/manifest.json')
    packets=[reg,manifest,load('data/metadata/E1128_code_freeze.json'),load('data/metadata/E1129_code_freeze.json'),load('results/E1129/production_output_freeze.json')]
    for packet in packets:verify(packet)
    assert not (R/'results/E1129/v1/audit.json').exists();summaries=[];ngroups=0;nlines=0;nsingle=0;maxcount=0.;maxgain=0.;maxfull=0.;nfirst=0
    for view in ('ZL_EVA','IT_EVA'):
        folder=f'results/E1129/v1/{view}';source=records(view,manifest);groupnames=sorted({r['group'] for r in source});rows=[]
        for index,group in enumerate(groupnames):
            rs=sorted([r for r in source if r['group']==group],key=lambda r:r['source_index']);assert len({r['fold'] for r in rs})==1 and len({r['mu'] for r in rs})==1
            saved=gz(f'{folder}/group_{index}.json.gz');counts=[r['k']-3 for r in rs];identity=dict(group=group,fold=rs[0]['fold'],lines=len(rs),glyphs=sum(r['l'] for r in rs))
            assert all(saved[k]==v for k,v in identity.items()) and saved['source_rows']==rs and saved['excess_counts']==counts
            value=independent_score(counts,rs[0]['mu'],[r['full_log'] for r in rs],[r['count_log'] for r in rs]);close(value,saved['score'])
            for model in MODELS:
                for c in COMPONENTS:maxcount=max(maxcount,abs(value['count_log_probabilities'][model][c]-saved['score']['count_log_probabilities'][model][c]))
                maxfull=max(maxfull,abs(value['full_group_log_probabilities'][model]-saved['score']['full_group_log_probabilities'][model]))
            for c in COMPONENTS:maxgain=max(maxgain,abs(value['gains_bits'][c]-saved['score']['gains_bits'][c]))
            assert abs(value['prequential'][0]['shared_log_probability']-rs[0]['count_log'])<=1e-9;nfirst+=1
            if len(rs)==1:
                assert all(v==0 for v in value['gains_bits'].values());assert all(abs(v)<=1e-9 for v in saved['score']['gains_bits'].values());nsingle+=1
            rows.append(dict(**identity,score=value));ngroups+=1;nlines+=len(rs);assert time.monotonic()-start<reg['phase_seconds'],'900-second audit cap'
        s=summary_independently(rows);s.update(configuration=view,max_group_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows),max_full_count_gain_residual=max(abs(r['score']['full_group_gain_residual']) for r in rows),
            max_original_marginal_residual=max(abs(r['score']['count_reference_residual']) for r in rows));close(s,load(f'{folder}/summary.json'));summaries.append(s)
        print(view,'exact integrated count/total/allocation/fullgroup probabilities verified',len(groupnames),round(time.monotonic()-start,2),flush=True)
    outcome=outcome_independently(summaries);close(dict(outcome=outcome,configurations=summaries),load('results/E1129/v1/summary.json'))
    for packet in packets:verify(packet)
    audit=dict(independent_integrated_extent_audit=True,outcome=outcome,physical_groups=ngroups,line_identities=nlines,single_line_zero_gain_groups=nsingle,first_line_marginal_checks=nfirst,
        bootstrap_draws=4000,max_count_log_difference=maxcount,max_gain_bits_difference=maxgain,max_full_group_log_difference=maxfull,seconds=time.monotonic()-start,
        new_parameter_fit=False,new_generation=False,new_raw_source=False,protected_scope=False)
    with (R/'results/E1129/v1/audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2);f.write('\n')
    print('E1129 audit PASS',outcome,ngroups,nlines,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
