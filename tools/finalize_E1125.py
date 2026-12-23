"""Seal exact common-selection diagnostic and preserve original baseline bytes."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def main():
    for name in ('data/metadata/E1125_preregistration.json','data/metadata/E1125_code_freeze.json','results/E1124/manifest.json','results/E1122/manifest.json','results/E1125/production_output_freeze.json'):
        for p,h in load(name)['bindings'].items():assert sha(p)==h,p
    audit=load('results/E1125/v1/audit.json');complete=load('results/E1125/v1/complete.json');usage=load('logs/research_run_20261026/usage_after_E1125.json')
    assert audit['independent_absorbing_audit'] and audit['outcome']==complete['outcome']=='CONT_RETAINS_ELIGIBLE_ADVANTAGE'
    write('results/E1125/exposure.json',dict(derived_TRAIN_only=True,new_raw_source=False,protected_scope_opened=False,new_fit=False,
        common_eligibility_only=True,no_actual_count_length_glyph_or_first_word_oracle=True,old_full_scores_unchanged=True,
        separate_witnesses=True,fixed_diagnostic_closed=True,certified_intermediate_breakthrough=False,
        allowance_used_percent=usage['core']['primary']['usedPercent'],allowance_remaining_percent=usage['remaining_primary_percent']))
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1125').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1125_preregistration.json','data/metadata/E1125_code_freeze.json','tools/prepare_E1125.py','tools/finalize_E1125.py',
        'reports/E1125_ELIGIBLE_LINE_REPORT.md','logs/research_run_20261026/E1125_qualification_initial.log','logs/research_run_20261026/E1125_qualification_final.log',
        'logs/research_run_20261026/E1125_production.log','logs/research_run_20261026/E1125_audit.log','logs/research_run_20261026/usage_before_E1125.json','logs/research_run_20261026/usage_after_E1125.json']
    bindings={p:sha(p) for p in sorted(set(paths))};write('results/E1125/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),outcome=audit['outcome'],independent_audit=audit,
        bytes_before_manifest=sum((R/p).stat().st_size for p in bindings),bindings=bindings))
    for p,h in bindings.items():assert sha(p)==h,p
    print('E1125 final seal verified',len(bindings),'artifacts; all original baseline seals unchanged')
if __name__=='__main__':main()
