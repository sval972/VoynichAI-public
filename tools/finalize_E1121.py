"""Seal completed fixed component ablation and strategy review; no new scores."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
def main():
    for packet in ('data/metadata/E1121_preregistration.json','data/metadata/E1121_code_freeze.json','results/E1120/manifest.json','results/E1121/production_output_freeze.json'):
        for p,h in load(packet)['bindings'].items():assert sha(p)==h,p
    complete=load('results/E1121/v1/complete.json');audit=load('results/E1121/v1/audit.json')
    assert audit['independent_audit'] and complete['outcome']==audit['outcome']=='LEXICAL_CONTRIBUTION_NOT_ESTABLISHED'
    write('results/E1121/exposure.json',dict(derived_TRAIN_only=True,E1120_manifest_sha256=sha('results/E1120/manifest.json'),
        new_raw_source=False,new_fit=False,old_source_audit_reused=True,first_q_event_masses_matched=True,original_word_count_supplied=True,
        separate_witnesses=True,no_VAL_FINAL_provider_TEST=True,no_images=True,original_partials_unchanged=True,fixed_ablation_closed=True,
        no_equivalence_acceptance=True,certified_intermediate_breakthrough=False,allowance_used_percent=7,allowance_remaining_percent=93))
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1121').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1121_preregistration.json','data/metadata/E1121_code_freeze.json','tools/prepare_E1121.py','tools/finalize_E1121.py',
        'reports/E1121_EMPIRICAL_MASK_ABLATION_REPORT.md','reports/RESEARCH_CYCLE4_SYNTHESIS_20261027.md',
        'logs/research_run_20261026/E1121_qualification_initial.log','logs/research_run_20261026/E1121_qualification_final.log',
        'logs/research_run_20261026/E1121_production.log','logs/research_run_20261026/E1121_audit.log']
    bindings={p:sha(p) for p in sorted(set(paths))}
    write('results/E1121/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),outcome=audit['outcome'],independent_audit=audit,
        bytes_before_manifest=sum((R/p).stat().st_size for p in bindings),bindings=bindings))
    for p,h in bindings.items():assert sha(p)==h,p
    print('E1121 completed ablation seal verified',len(bindings),'artifacts; original baselines unchanged')
if __name__=='__main__':main()
