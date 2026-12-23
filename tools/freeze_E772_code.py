from pathlib import Path
from datetime import datetime, timezone
import json, hashlib
root = Path(__file__).resolve().parents[1]
q = json.loads((root / 'results/E772/v1/qualification.json').read_text())
assert q['status'] == 'PASS' and not (root / 'results/E772/v1/admission').exists()
for p, h in q['bindings'].items(): assert hashlib.sha256((root / p).read_bytes()).hexdigest() == h, p
paths = list(q['bindings']) + ['results/E772/v1/qualification.json', 'data/metadata/E772_preregistration.json',
         'src/corpus/http_entity_retention.py', 'src/corpus/retained_transfer.py', 'tools/run_with_storage_base_guard_v4.py',
         'tools/prepare_E772_implementation.py', 'data/metadata/E772_code_derivation.json']
r = dict(utc=datetime.now(timezone.utc).isoformat(), before_GET=True, source_free_cases=q['source_free_cases'],
         bindings={p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in paths})
with (root / 'data/metadata/E772_code_freeze.json').open('x', encoding='utf-8') as f:
    json.dump(r, f, indent=2); f.write('\n')
print(json.dumps(dict(frozen_paths=len(paths), before_GET=True)))
