"""Seal completed latent extent comparison and retain pre-native fixture failure."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def main():
    for name in ('data/metadata/E1128_preregistration.json','data/metadata/E1128_code_freeze.json','results/E1122/manifest.json','results/E1124/manifest.json','results/E1125/manifest.json','results/E1126/manifest.json','results/E1127/manifest.json','results/E1128/production_output_freeze.json'):
        for p,h in load(name)['bindings'].items():assert sha(p)==h,p
    a=load('results/E1128/v1/audit.json');c=load('results/E1128/v1/complete.json');u=load('logs/research_run_20261026/usage_after_E1128.json')
    assert a['independent_budget_audit'] and a['outcome']==c['outcome']=='WORD_BUDGET_JOINT_ADVANTAGE'
    write('results/E1128/exposure.json',dict(derived_TRAIN_only=True,new_budget_mean_fits=20,new_character_fit=False,new_generation=False,new_raw_source=False,protected_scope_opened=False,
        separate_witnesses=True,charged_latent_amount=True,no_actual_target_budget_or_firstword_oracle_to_overall_law=True,
        same_fixed_budget_family=True,old_full_baselines_unchanged=True,fixture_failure_preserved_pre_native=True,fixed_comparison_closed=True,
        no_physical_width_or_linguistic_word_identity_claim=True,certified_intermediate_breakthrough=False,
        allowance_used_percent=u['core']['primary']['usedPercent'],allowance_remaining_percent=u['remaining_primary_percent']))
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1128').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1128_preregistration.json','data/metadata/E1128_code_freeze.json','tools/prepare_E1128.py','tools/finalize_E1128.py','reports/E1128_LATENT_LINE_BUDGET_REPORT.md',
        'logs/research_run_20261026/E1128_qualification_initial.log','logs/research_run_20261026/E1128_qualification_extended.log','logs/research_run_20261026/E1128_qualification_final.log',
        'logs/research_run_20261026/E1128_qualification_qualified.log','logs/research_run_20261026/E1128_fixture_correction.md',
        'logs/research_run_20261026/E1128_production.log','logs/research_run_20261026/E1128_audit.log','logs/research_run_20261026/usage_before_E1128.json','logs/research_run_20261026/usage_after_E1128.json']
    bindings={p:sha(p) for p in sorted(set(paths))};write('results/E1128/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),outcome=a['outcome'],independent_audit=a,
        bytes_before_manifest=sum((R/p).stat().st_size for p in bindings),bindings=bindings))
    for p,h in bindings.items():assert sha(p)==h,p
    print('E1128 final seal verified',len(bindings),'artifacts; fixture failure and original baselines preserved')
if __name__=='__main__':main()
