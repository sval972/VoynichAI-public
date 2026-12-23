"""Seal same-marginal shared-extent comparison without changing upstream results."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def main():
    for name in ('data/metadata/E1129_preregistration.json','data/metadata/E1129_code_freeze.json','results/E1128/manifest.json','results/E1129/production_output_freeze.json'):
        for p,h in load(name)['bindings'].items():assert sha(p)==h,p
    a=load('results/E1129/v1/audit.json');c=load('results/E1129/v1/complete.json');u=load('logs/research_run_20261026/usage_after_E1129.json')
    assert a['independent_integrated_extent_audit'] and a['outcome']==c['outcome']=='SHARED_JOINT_ADVANTAGE'
    write('results/E1129/exposure.json',dict(derived_E1128_TRAIN_only=True,new_parameter_fit=False,new_generation=False,new_raw_source=False,protected_scope_opened=False,
        separate_witnesses=True,exact_same_unconditional_line_marginals=True,all_original_opportunities_charged=True,latent_rate_integrated_not_free_group_fit=True,
        before_target_count_updates=True,exchangeable_not_syntax_or_chronology=True,all_single_line_groups_retained=True,fixed_sharing_policy_closed=True,
        certified_intermediate_breakthrough=False,allowance_used_percent=u['core']['primary']['usedPercent'],allowance_remaining_percent=u['remaining_primary_percent']))
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1129').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1129_preregistration.json','data/metadata/E1129_code_freeze.json','tools/prepare_E1129.py','tools/finalize_E1129.py','reports/E1129_SHARED_WORD_EXTENT_REPORT.md',
        'logs/research_run_20261026/E1129_qualification_initial.log','logs/research_run_20261026/E1129_qualification_final.log',
        'logs/research_run_20261026/E1129_production.log','logs/research_run_20261026/E1129_audit.log','logs/research_run_20261026/usage_before_E1129.json','logs/research_run_20261026/usage_after_E1129.json']
    bindings={p:sha(p) for p in sorted(set(paths))};write('results/E1129/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),outcome=a['outcome'],independent_audit=a,
        bytes_before_manifest=sum((R/p).stat().st_size for p in bindings),bindings=bindings))
    for p,h in bindings.items():assert sha(p)==h,p
    print('E1129 final seal verified',len(bindings),'artifacts; unchanged priors/source/line marginals preserved')
if __name__=='__main__':main()
