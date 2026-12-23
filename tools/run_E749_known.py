from pathlib import Path
from datetime import datetime,timezone
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unknown_key_junction import UnknownKeyJunction
safe=load('data/metadata/E749_worker_input_freeze.json');verify_bindings(safe['bindings']);cfg=load('data/processed/E749/search_input.json');truth=load('results/E749/v1/reference_truth.json');out=Path('results/E749/v1/known');assert not out.exists();out.mkdir();start=time.perf_counter()
model=UnknownKeyJunction(cfg['words'],cfg['rules'],cfg['plaintext_alphabet']);assert model.compiler.receipt['transition_sha256']==safe['expected_compiler_transition_sha256']
r=model.search(cfg['ciphertext'],truth['reference_visible_key'],cfg['max_known_states'],cfg['max_known_edges'],max(0,cfg['known_seconds']-(time.perf_counter()-start)))
savegz(out/'graph.jsonl.gz',[r['graph']]);savegz(out/'accepted_keys.jsonl.gz',r['accepted_keys']);dump(out/'compiler_receipt.json',model.compiler.receipt);dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),**r['summary'],phase_seconds=time.perf_counter()-start));print(r['summary'])
