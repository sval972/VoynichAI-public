"""Seal the completed full-line generation ensemble and independent replay."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def main():
    for name in ('data/metadata/E1126_preregistration.json','data/metadata/E1126_code_freeze.json','results/E1124/manifest.json','results/E1125/manifest.json','results/E1122/manifest.json','results/E1126/production_output_freeze.json'):
        for p,h in load(name)['bindings'].items():assert sha(p)==h,p
    a=load('results/E1126/v1/audit.json');c=load('results/E1126/v1/complete.json');u=load('logs/research_run_20261026/usage_after_E1126.json')
    assert a['independent_seeded_line_audit'] and a['no_censors'] and c['complete'] and a['model_results']==c['model_results']
    assert a['accepted_line_replays']==c['accepted_lines']==176046 and a['total_attempt_replays']==c['total_attempts']==222381
    write('results/E1126/exposure.json',dict(derived_TRAIN_only=True,new_fit=False,new_raw_source=False,protected_scope_opened=False,separate_witnesses=True,
        generated_counts_lengths_and_first_words=True,whole_attempt_selection_only=True,all_rejected_attempts_preserved=True,no_censors=True,
        single_line_groups_retained=True,fixed_generation_study_closed=True,certified_intermediate_breakthrough=False,
        allowance_used_percent=u['core']['primary']['usedPercent'],allowance_remaining_percent=u['remaining_primary_percent']))
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1126').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1126_preregistration.json','data/metadata/E1126_code_freeze.json','tools/prepare_E1126.py','tools/finalize_E1126.py',
        'reports/E1126_FREE_LINE_COLLISION_REPORT.md','logs/research_run_20261026/E1126_qualification_initial.log','logs/research_run_20261026/E1126_qualification_final.log',
        'logs/research_run_20261026/E1126_production.log','logs/research_run_20261026/E1126_audit.log','logs/research_run_20261026/usage_before_E1126.json',
        'logs/research_run_20261026/usage_before_E1126_audit.json','logs/research_run_20261026/usage_after_E1126.json']
    bindings={p:sha(p) for p in sorted(set(paths))};write('results/E1126/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),model_results=a['model_results'],
        independent_audit=a,bytes_before_manifest=sum((R/p).stat().st_size for p in bindings),bindings=bindings))
    for p,h in bindings.items():assert sha(p)==h,p
    print('E1126 final seal verified',len(bindings),'artifacts; old baselines unchanged')
if __name__=='__main__':main()
