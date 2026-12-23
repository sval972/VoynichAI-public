"""Seal first native v2 result and original pre-native v1 park without reruns."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
def main():
    packets=['data/metadata/E1120_preregistration.json','data/metadata/E1120_v1_pre_native_park.json','data/metadata/E1120_v2_preregistration.json',
        'data/metadata/E1120_v2_code_freeze.json','results/E1120/v2_production_output_freeze.json']
    for packet in packets:
        for p,h in load(packet)['bindings'].items():assert sha(p)==h,p
    assert not (R/'results/E1120/v1').exists()
    assert not load('data/metadata/E1120_source_free_qualification.json')['feasible']
    complete=load('results/E1120/v2/complete.json');audit=load('results/E1120/v2/audit.json')
    assert audit['independent_audit'] and audit['outcome']==complete['outcome']=='MASK_WORD_LAW_SUPPORTED'
    write('results/E1120/exposure.json',dict(existing_TRAIN_only=True,source_sha256=sha('results/E030/v1/records.jsonl.gz'),
        strict_native_witnesses_separate=True,EVA_only=True,same_unspaced_line_and_word_count_supplied=True,internal_cuts_are_targets=True,
        no_new_source_or_image=True,no_VAL_FINAL_provider_TEST=True,no_original_partial_repair=True,v1_cost_failure_preserved=True,v1_native_output_absent=True,
        first_native_version='v2',fixed_two_law_comparison_closed=True,certified_intermediate_breakthrough=False,allowance_used_percent=7,allowance_remaining_percent=93))
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1120').rglob('*') if p.is_file()]
    paths+=packets[:-1]+['data/metadata/E1120_source_free_qualification.json','data/metadata/E1120_v2_source_free_qualification.json',
        'reports/E1120_BOUNDARY_MASK_REPORT.md','tools/finalize_E1120.py','tools/prepare_E1120.py',
        'logs/research_run_20261026/E1120_qualification_initial.log','logs/research_run_20261026/E1120_qualification_oracle.log',
        'logs/research_run_20261026/E1120_qualification_cost.log','logs/research_run_20261026/E1120_v2_qualification.log',
        'logs/research_run_20261026/E1120_v2_production.log','logs/research_run_20261026/E1120_v2_audit.log']
    bindings={p:sha(p) for p in sorted(set(paths))}
    write('results/E1120/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),outcome=audit['outcome'],independent_audit=audit,
        first_native_version='v2',v1_status='PARKED_PRE_NATIVE_COST_GATE',bytes_before_manifest=sum((R/p).stat().st_size for p in bindings),bindings=bindings))
    for p,h in bindings.items():assert sha(p)==h,p
    print('E1120 verified final seal',len(bindings),'artifacts; v1 original cost failure/absence retained')
if __name__=='__main__':main()
