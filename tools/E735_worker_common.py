"""Data input is only the minimal frozen public search input plus optional map."""
from pathlib import Path
from datetime import datetime,timezone
import time,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unknown_key_junction import UnknownKeyJunction

def run_worker(arm,initial_map=None):
    assert arm in ('known','unknown')
    safe=load('data/metadata/E735_worker_input_freeze.json');verify_bindings(safe['bindings'])
    cfg=load('data/processed/E735/search_input.json');assert set(cfg)=={'ciphertext','visible_symbols','plaintext_alphabet','words','rules','max_states','max_edges','seconds_cap','max_compiler_records','max_trie_nodes'}
    assert cfg['max_states']==10000 and cfg['max_edges']==100000 and cfg['seconds_cap']==600 and cfg['max_compiler_records']==cfg['max_trie_nodes']==1000000
    assert len(cfg['words'])==2257 and len(cfg['rules'])==1468 and len(cfg['plaintext_alphabet'])==52
    if arm=='unknown':assert initial_map is None
    out=Path('results/E735/v1')/arm;assert not out.exists();out.mkdir(parents=True);start=time.perf_counter()
    dump(out/'started.json',dict(utc=datetime.now(timezone.utc).isoformat(),arm=arm,input_sha256=sha('data/processed/E735/search_input.json'),initial_map_supplied=initial_map is not None,data_input='MINIMAL_FROZEN_SEARCH_INPUT_ONLY',safe_metadata_sha256=sha('data/metadata/E735_worker_input_freeze.json')))
    model=UnknownKeyJunction(cfg['words'],cfg['rules'],cfg['plaintext_alphabet'],cfg['max_compiler_records'],cfg['max_trie_nodes']);dump(out/'compiler_receipt.json',model.compiler.receipt)
    assert model.compiler.receipt['transition_sha256']==safe['expected_compiler_transition_sha256']
    def checkpoint(expanded,graph):
        savegz(out/f'checkpoint_{expanded:06d}.jsonl.gz',[dict(utc=datetime.now(timezone.utc).isoformat(),input_sha256=sha('data/processed/E735/search_input.json'),graph=graph)])
        assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<67108864
    result=model.search(cfg['ciphertext'],initial_map,cfg['max_states'],cfg['max_edges'],max(0,600-(time.perf_counter()-start)),checkpoint)
    savegz(out/'graph.jsonl.gz',[result['graph']]);savegz(out/'accepted_keys.jsonl.gz',result['accepted_keys']);dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),arm=arm,**result['summary'],phase_seconds=time.perf_counter()-start,source_reference_compared=False))
    assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<67108864
    print(dict(arm=arm,**result['summary']))
