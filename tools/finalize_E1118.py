"""Post-audit documentation seal; performs no fitting or source-body reading."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def write(p,value):
    with (ROOT/p).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
def main():
    for packet in ('data/metadata/E1118_preregistration.json','data/metadata/E1118_code_freeze.json','results/E1118/production_output_freeze.json'):
        for p,h in load(packet)['bindings'].items():assert sha(p)==h,p
    audit=load('results/E1118/v1/audit.json');complete=load('results/E1118/v1/complete.json')
    assert audit['independent_scalar_audit'] and audit['outcome']==complete['outcome']=='CRITERION_NOT_MET'
    write('results/E1118/exposure.json',dict(existing_TRAIN_only=True,source='results/E030/v1/records.jsonl.gz',
        source_sha256=sha('results/E030/v1/records.jsonl.gz'),native_five_folds_unchanged=True,
        separate_witnesses=True,representations_not_independent=True,no_new_source=True,no_image=True,
        no_VAL_FINAL_provider_TEST=True,no_E1117_unit_or_target_feature=True,E1117_original_partial_closed=True,
        fixed_model_version_closed=True,allowance_used_percent=6,allowance_remaining_percent=94))
    paths=[p.relative_to(ROOT).as_posix() for p in (ROOT/'results/E1118').rglob('*') if p.is_file()]
    paths+=['data/metadata/E1118_preregistration.json','data/metadata/E1118_code_freeze.json',
        'reports/E1118_WORD_CLASS_SEQUENCE_REPORT.md','tools/finalize_E1118.py',
        'logs/research_run_20261026/E1118_production.log','logs/research_run_20261026/E1118_audit.log',
        'logs/research_run_20261026/E1118_source_free_qualification.log']
    bindings={p:sha(p) for p in sorted(paths)}
    write('results/E1118/manifest.json',dict(utc=datetime.now(timezone.utc).isoformat(),outcome=complete['outcome'],
        independent_audit=audit,production_seconds=complete['seconds'],
        bytes_before_manifest=sum((ROOT/p).stat().st_size for p in paths),bindings=bindings))
    for p,h in load('results/E1118/manifest.json')['bindings'].items():assert sha(p)==h,p
    print('E1118 documentation seal verified',len(bindings),'artifacts; original outputs unchanged')
if __name__=='__main__':main()
