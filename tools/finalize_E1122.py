"""Seal count-free native comparison; no new predictions or source bodies."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
def main():
    packets=['data/metadata/E1122_preregistration.json','data/metadata/E1122_code_freeze.json','results/E1120/manifest.json','results/E1121/manifest.json','results/E1122/production_output_freeze.json']
    for packet in packets:
        for p,h in load(packet)['bindings'].items():assert sha(p)==h,p
    for packet in ('data/metadata/E1120_preregistration.json','data/metadata/E1120_v2_code_freeze.json','data/metadata/E1121_preregistration.json','data/metadata/E1121_code_freeze.json'):
        for p,h in load(packet)['bindings'].items():
            if p.endswith('.py') and p.startswith(('src/','tools/','tests/')):assert sha(p)==h,p
    audit=load('results/E1122/v1/audit.json');complete=load('results/E1122/v1/complete.json')
    assert audit['independent_segment_audit'] and audit['outcome']==complete['outcome']=='COUNT_FREE_STATE_SUPPORTED'
    write('results/E1122/exposure.json',dict(derived_TRAIN_only=True,new_raw_source=False,old_source_audit_reused=True,
        new_LM_fit=False,geometric_stop_from_frozen_other_fold_counts=True,held_word_count_input=False,all_binary_masks=True,
        predictions_written_before_target_scores=True,same_k_controls_post_production_freeze_only=True,
        no_VAL_FINAL_provider_TEST=True,no_images=True,no_original_partial_repair=True,fixed_comparison_closed=True,
        certified_intermediate_breakthrough=False,allowance_used_percent=7,allowance_remaining_percent=93))
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1122').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1122_preregistration.json','data/metadata/E1122_code_freeze.json','tools/prepare_E1122.py','tools/finalize_E1122.py',
        'reports/E1122_COUNT_FREE_GAP_STATE_REPORT.md','logs/research_run_20261026/E1122_qualification_initial.log',
        'logs/research_run_20261026/E1122_qualification_final.log','logs/research_run_20261026/E1122_production.log','logs/research_run_20261026/E1122_audit.log']
    bindings={p:sha(p) for p in sorted(set(paths))}
    write('results/E1122/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),outcome=audit['outcome'],independent_audit=audit,
        bytes_before_manifest=sum((R/p).stat().st_size for p in bindings),bindings=bindings))
    for p,h in bindings.items():assert sha(p)==h,p
    print('E1122 completed count-free seal verified',len(bindings),'artifacts; previous outputs unchanged')
if __name__=='__main__':main()
