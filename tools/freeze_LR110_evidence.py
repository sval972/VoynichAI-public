"""Freeze the bounded negative retrieval result; no new source reads."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re

root = Path(__file__).resolve().parents[1]
out = root/'results/LR110/v1'
out.mkdir(parents=True, exist_ok=False)
paths = sorted((root/'literature/notes/LR110').glob('*.json'))
records = [json.loads(p.read_text(encoding='utf-8')) for p in paths]
ledger = []
for match in re.finditer(r'(?m)^([^\n]+) \((https://[^\n)]+)\)', records[0]['result']):
    ledger.append(dict(rank=len(ledger)+1, title=match[1], url=match[2],
                       decision='EXCLUDE_WRONG_MANUSCRIPT_TRANSCRIPTION_OR_TRANSLATION_SERVICE',
                       basis='Returned source identifier differs from MS-EMMANUEL-COLLEGE-00070; no manifest/image route for target supplied'))
result = dict(utc=datetime.now(timezone.utc).isoformat(),
              queries=2, opens=0, finds=0, images_or_corpus_reads=0,
              P0='PENDING_INDEPENDENT_AUDIT', P1='NOT_READY', P2='NOT_ASSESSED',
              reason='NO_TARGET_MANIFEST_OR_IMAGE_ROUTE_IN_TWO_FIXED_SEARCH_RETURNS',
              candidate_selected=None, candidates=ledger,
              second_query_empty=records[1]['result'].startswith('Empty search results'),
              no_general_unavailability_inference=True,
              documentary_returns_not_native_features=True, scope_closed=True,
              bindings={p.relative_to(root).as_posix():dict(bytes=p.stat().st_size,
                         sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths})
with (out/'evidence_freeze.json').open('x', encoding='utf-8') as f:
    json.dump(result, f, indent=2); f.write('\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('candidates','bindings')}, indent=2))
