"""Seal completed fixed full-line word-memory contrast; no new scientific scores."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def main():
    for name in ('data/metadata/E1127_preregistration.json','data/metadata/E1127_code_freeze.json','results/E1120/manifest.json','results/E1121/manifest.json','results/E1122/manifest.json','results/E1124/manifest.json','results/E1125/manifest.json','results/E1126/manifest.json','results/E1127/production_output_freeze.json'):
        for p,h in load(name)['bindings'].items():assert sha(p)==h,p
    a=load('results/E1127/v1/audit.json');c=load('results/E1127/v1/complete.json');u=load('logs/research_run_20261026/usage_after_E1127.json')
    assert a['independent_exact_word_audit'] and a['outcome']==c['outcome']=='FULL_LINE_CRITERION_NOT_MET'
    write('results/E1127/exposure.json',dict(derived_TRAIN_only=True,new_fit=False,new_raw_source=False,protected_scope_opened=False,new_generation=False,separate_witnesses=True,
        original_mixture_weight_unchanged=True,full_line_primary_no_actual_count_length_glyph_firstword_oracle=True,common_stopping_selection_cancels=True,
        original_baselines_unchanged=True,fixed_contrast_closed=True,no_word_memory_or_language_rejection=True,certified_intermediate_breakthrough=False,
        allowance_used_percent=u['core']['primary']['usedPercent'],allowance_remaining_percent=u['remaining_primary_percent']))
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1127').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1127_preregistration.json','data/metadata/E1127_code_freeze.json','tools/prepare_E1127.py','tools/finalize_E1127.py','reports/E1127_COMPLETE_WORD_MEMORY_REPORT.md',
        'logs/research_run_20261026/E1127_qualification_initial.log','logs/research_run_20261026/E1127_qualification_final.log','logs/research_run_20261026/E1127_production.log',
        'logs/research_run_20261026/E1127_audit.log','logs/research_run_20261026/usage_before_E1127.json','logs/research_run_20261026/usage_after_E1127.json']
    bindings={p:sha(p) for p in sorted(set(paths))};write('results/E1127/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),outcome=a['outcome'],independent_audit=a,
        bytes_before_manifest=sum((R/p).stat().st_size for p in bindings),bindings=bindings))
    for p,h in bindings.items():assert sha(p)==h,p
    print('E1127 final seal verified',len(bindings),'artifacts; old baselines unchanged')
if __name__=='__main__':main()
