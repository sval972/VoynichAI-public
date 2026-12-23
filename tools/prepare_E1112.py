"""Register the TRAIN-only full-word q-channel comparison, no VAL access."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    out=ROOT/'data/metadata/E1112_preregistration.json';assert not out.exists()
    old=json.loads((ROOT/'data/metadata/E1107_preregistration.json').read_text())['bindings']
    paths=['results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json',
        'data/metadata/folio_split.json','data/metadata/E005_development_folds.json',
        'results/E712/v1/ZL_strict-v1_native_STA/analysis.json','results/E712/v1/IT_strict-v1_native_STA/analysis.json']
    bindings={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    assert all(bindings[p]==old[p] for p in paths)
    for p in ('experiments/E1112_PRODUCTIVE_Q_WORD_PROTOCOL.md','tools/prepare_E1112.py',
              'src/statistics/backoff_canonical_surface_probability.py','src/statistics/canonical_surface_probability.py'):
        bindings[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    out.write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),bindings=bindings,
        before_analysis_code_and_scores=True,TRAIN_only=True,no_VAL_feature_design=True,
        phase_seconds=900,output_cap_bytes=67108864,generation_repetitions=2),indent=2)+'\n',encoding='utf-8')
    print('E1112 registered; original TRAIN identities/EOS reference frozen; no VAL input')

if __name__=='__main__':
    main()
