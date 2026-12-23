"""Freeze prefix-content continuation question before new implementation."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
ps=['experiments/20261031_CYCLE8_PREFIX_CONTENT_DECISION.md','experiments/E1138_PREFIX_GLYPH_TRANSFER_PROTOCOL.md','tools/prepare_E1138.py','results/E1122/manifest.json','results/E1124/manifest.json','results/E1137/manifest.json','reports/E1136_GLYPH_COUNT_GIVEN_RECURRENCE_REPORT.md','reports/E1137_LOCAL_TRANSITION_RECURRENCE_REPORT.md','tools/E1137_io.py','tools/E1124_line_oracle.py','tools/E1124_inputs.py','src/statistics/productive_q_words.py','src/statistics/continuous_line.py','src/statistics/wholeword_cache.py']
with (R/'data/metadata/E1138_preregistration.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_code_scores=True,TRAIN_only=True,provided_prefix_words=2,concentration=20,update_only_glyphchoice=True,freeze_counts_after_prefix=True,complete_suffix_not_full_line=True,newfit=False,phase_seconds=900,audit_seconds=900,output_cap_bytes=33554432,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ps}),f,indent=2);f.write('\n')
print('E1138 prefix-glyph continuation transfer prospectively registered')
