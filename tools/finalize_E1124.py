"""Seal the completed full-line comparison without new scientific execution."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def main():
    for name in ('data/metadata/E1124_preregistration.json','data/metadata/E1124_code_freeze.json','results/E1122/manifest.json','results/E1123/manifest.json','results/E1124/production_output_freeze.json'):
        for p,h in load(name)['bindings'].items():assert sha(p)==h,p
    audit=load('results/E1124/v1/audit.json');complete=load('results/E1124/v1/complete.json');usage=load('logs/research_run_20261026/usage_after_E1124.json')
    assert audit['independent_line_audit'] and audit['outcome']==complete['outcome']=='CONTINUOUS_JOINT_ADVANTAGE'
    write('results/E1124/exposure.json',dict(derived_TRAIN_only=True,new_raw_source=False,protected_scope_opened=False,old_source_audit_reused=True,
        separate_witnesses=True,full_line_primary_no_glyph_length_count_or_first_word_oracle=True,secondary_given_glyphs=True,
        all_masks_and_counts=True,certified_intermediate_breakthrough=False,fixed_comparison_closed=True,
        allowance_used_percent=usage['core']['primary']['usedPercent'],allowance_remaining_percent=usage['remaining_primary_percent']))
    paths=[p.relative_to(R).as_posix() for p in (R/'results/E1124').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1124_preregistration.json','data/metadata/E1124_code_freeze.json','tools/prepare_E1124.py','tools/finalize_E1124.py',
        'reports/E1124_FULL_LINE_PROCESS_REPORT.md','logs/research_run_20261026/E1124_qualification_initial.log','logs/research_run_20261026/E1124_qualification_final.log',
        'logs/research_run_20261026/E1124_production.log','logs/research_run_20261026/E1124_audit.log','logs/research_run_20261026/usage_before_E1124.json','logs/research_run_20261026/usage_after_E1124.json']
    bindings={p:sha(p) for p in sorted(set(paths))};write('results/E1124/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),outcome=audit['outcome'],
        independent_audit=audit,bytes_before_manifest=sum((R/p).stat().st_size for p in bindings),bindings=bindings))
    for p,h in bindings.items():assert sha(p)==h,p
    print('E1124 final seal verified',len(bindings),'artifacts; no baseline bytes changed')
if __name__=='__main__':main()
