"""Register E1107 without reading manuscript source bodies."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def main():
    destination = ROOT / 'data/metadata/E1107_preregistration.json'
    assert not destination.exists(), 'Preserve registration'
    old = json.loads((ROOT / 'data/metadata/E713_preregistration.json').read_text(encoding='utf-8'))
    paths = ['results/E030/v1/records.jsonl.gz', 'results/E030/v1/memberships.json',
             'data/metadata/folio_split.json']
    for path in paths:
        assert digest(path) == old['bindings'][path], path
    paths += ['data/metadata/E005_development_folds.json',
              'results/E712/v1/ZL_strict-v1_native_STA/analysis.json',
              'results/E712/v1/IT_strict-v1_native_STA/analysis.json',
              'experiments/E1107_WORD_SCREENING_PROTOCOL.md',
              'experiments/20261026_CANDIDATE_DECISION_PACKET.md', 'tools/prepare_E1107.py']
    data = dict(utc=datetime.now(timezone.utc).isoformat(), experiment='E1107',
                bindings={p: digest(p) for p in paths},
                before_analysis_code_and_scores=True, user_authorized_execution=True,
                source='existing TRAIN only; no new source or protected access',
                phase_seconds=600, output_cap_bytes=67108864)
    destination.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
    print('E1107 registered; source identities verified; no source text displayed')

if __name__ == '__main__':
    main()
