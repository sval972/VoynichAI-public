"""Register finite primary grammar discovery, not manuscript feature/effect work."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
ps=['experiments/20261031_CYCLE10_GRAMMAR_CANDIDATE_DECISION.md','experiments/E1148_STOLFI_GRAMMAR_READINESS_PROTOCOL.md','tools/prepare_E1148.py','data/metadata/E1148_Stolfi_root_source_history.json','literature/notes/corpus_sources.md','reports/E026_GENERATOR_BUILD_REPORT.md','reports/E027_GENERATOR_COMPARISON_REPORT.md','reports/E1147_PAGE_LEAF_PROFILE_REPORT.md','results/E1147/manifest.json']
with (R/'data/metadata/E1148_preregistration.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_search_or_new_source_reads=True,queries=['Jorge Stolfi Voynich core mantle crust grammar','site:ic.unicamp.br/~stolfi/voynich word grammar core mantle crust'],primary_domain='ic.unicamp.br',raw_GET_attempt_cap=2,semantic_open_cap=2,entity_cap=4194304,request_seconds=30,source_example_native_use_authorized=False,corpus_or_image_access_authorized=False,native_effects_authorized=False,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ps}),f,indent=2);f.write('\n')
print('E1148boundedprimarygrammarreadiness registered beforediscovery; no nativeeffect')
