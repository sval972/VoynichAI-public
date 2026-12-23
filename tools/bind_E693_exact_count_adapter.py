from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E693_preregistration.json')['bindings']);assert load('results/E694/retention_validation.json')['all_complete'];assert not Path('results/E693/v1').exists();paths=['experiments/E693_EXACT_COUNT_ADAPTER_AMENDMENT.md','tools/bind_E693_exact_count_adapter.py','src/statistics/joint_stream_key_fast_counts.py','results/E694/v1/independent_audit.json','results/E694/report_artifact_manifest.json'];dest=Path('data/metadata/E693_exact_count_adapter_binding.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_transfer_inputs_and_results=True,source_and_model_and_caps_unchanged=True))
