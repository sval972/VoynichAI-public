"""Seal the completed projection comparison; no new source or scores."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
def main():
    for packet in ('data/metadata/E1123_preregistration.json','data/metadata/E1123_code_freeze.json','results/E1122/manifest.json','results/E1121/manifest.json','results/E1123/production_output_freeze.json'):
        for p,h in load(packet)['bindings'].items():assert sha(p)==h,p
    audit=load('results/E1123/v1/audit.json');complete=load('results/E1123/v1/complete.json')
    assert audit['independent_projection_audit'] and audit['outcome']==complete['outcome']=='CRITERION_NOT_MET'
    write('results/E1123/exposure.json',dict(derived_TRAIN_only=True,new_raw_source=False,new_fit=False,old_source_audit_reused=True,
        separate_witnesses=True,no_VAL_FINAL_provider_TEST=True,no_images=True,predictions_before_target_score=True,
        matched_cut_marginals_and_expected_counts=True,full_count_polynomial_before_target=True,fixed_diagnostic_closed=True,
        no_independence_or_zero_effect_claim=True,certified_intermediate_breakthrough=False,allowance_used_percent=0,allowance_remaining_percent=100))
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1123').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1123_preregistration.json','data/metadata/E1123_code_freeze.json','tools/prepare_E1123.py','tools/finalize_E1123.py',
        'reports/E1123_MATCHED_MARGINAL_PROJECTION_REPORT.md','logs/research_run_20261026/E1123_qualification_initial.log',
        'logs/research_run_20261026/E1123_qualification_final.log','logs/research_run_20261026/E1123_production.log','logs/research_run_20261026/E1123_audit.log']
    bindings={p:sha(p) for p in sorted(set(paths))}
    write('results/E1123/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),outcome=audit['outcome'],independent_audit=audit,
        bytes_before_manifest=sum((R/p).stat().st_size for p in bindings),bindings=bindings))
    for p,h in bindings.items():assert sha(p)==h,p
    print('E1123 final seal verified',len(bindings),'artifacts; all old baseline bytes unchanged')
if __name__=='__main__':main()
