"""Retain original annotation drafts without changing observations or their gate."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];out=R/'data/metadata/E841_original_UTF8_annotation_inputs';out.mkdir(exist_ok=False);rows=[]
for page in range(25,31):
 source=R/f'tmp/E841_page{page:02}_observation_input.json';raw=source.read_bytes();json.loads(raw.decode('utf8'));dest=out/source.name
 with dest.open('xb') as f:f.write(raw)
 rows.append(dict(PDF_page=page,original_path=source.relative_to(R).as_posix(),retained_path=dest.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),source_last_write_UTC=datetime.fromtimestamp(source.stat().st_mtime,timezone.utc).isoformat()))
record=dict(utc=datetime.now(timezone.utc).isoformat(),retained_inputs=rows,original_source_images_observations_and_failed_decider_unchanged=True,no_original_gate_repair=True,draft_timestamps_not_independent_existence_or_semantic_truth_proof=True,encoding_diagnosis_exploratory_not_yet_qualified=True,no_new_source_or_page_view=True)
with (R/'data/metadata/E841_original_UTF8_annotation_input_manifest.json').open('x',encoding='utf8') as f:json.dump(record,f,indent=2);f.write('\n')
print('Six original UTF8 drafts copied byte-for-byte; originals and partial gate unchanged.')
