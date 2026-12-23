"""Minimal-input workers; unknown phases never load source/reference data."""
from pathlib import Path
from datetime import datetime,timezone
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unknown_key_junction import UnknownKeyJunction,equality_signature,extend_injection
from src.statistics.relaxed_key_domains import RelaxedKeyDomains,complete_edge_filter
from src.statistics.pruned_key_junction import PrunedKeyJunction

def run(arm,initial_map=None):
    assert arm in ('known','pruning','base','filtered')
    safe=load('data/metadata/E745_worker_input_freeze.json');verify_bindings(safe['bindings'])
    cfg=load('data/processed/E745/search_input.json')
    assert cfg['max_states']==10000 and cfg['max_edges']==100000 and cfg['key_phase_seconds']==120 and cfg['relax_phase_seconds']==60
    assert cfg['relax_max_states']==10000 and cfg['relax_max_edges']==1000000 and cfg['max_passes']==8
    assert len(cfg['words'])==2257 and len(cfg['rules'])==1468 and len(cfg['plaintext_alphabet'])==52
    assert (initial_map is not None)==(arm=='known')
    out=Path('results/E745/v1')/arm;assert not out.exists();out.mkdir();start=time.perf_counter()
    dump(out/'started.json',dict(utc=datetime.now(timezone.utc).isoformat(),arm=arm,input_sha256=sha('data/processed/E745/search_input.json'),initial_map_supplied=initial_map is not None,minimal_input_only=True))
    cls=RelaxedKeyDomains if arm=='pruning' else PrunedKeyJunction if arm=='filtered' else UnknownKeyJunction
    model=cls(cfg['words'],cfg['rules'],cfg['plaintext_alphabet']);dump(out/'compiler_receipt.json',model.compiler.receipt)
    assert model.compiler.receipt['transition_sha256']==safe['expected_compiler_transition_sha256']
    if arm=='pruning':
        p=model.propagate(cfg['ciphertext'],max_states=cfg['relax_max_states'],max_edges=cfg['relax_max_edges'],max_passes=cfg['max_passes'],seconds_cap=max(0,cfg['relax_phase_seconds']-(time.perf_counter()-start)))
        savegz(out/'propagation.jsonl.gz',[p]);savegz(out/'compiler_records.jsonl.gz',model.compiler.records)
        summary=dict(status=p['status'],reason=p['reason'],steps=len(p['steps']),domain_pairs=sum(map(len,p['domains'])),initial_domain_pairs=cfg['visible_symbols']*len(cfg['plaintext_alphabet']),complete_graph_available=p['last_complete_graph'] is not None)
    else:
        domains=mask=None
        if arm=='filtered':
            verify_bindings(load('data/metadata/E745_pruning_output_freeze.json')['bindings'])
            p=readgz('results/E745/v1/pruning/propagation.jsonl.gz')[0];domains=p['domains'];mask=complete_edge_filter(p)
        if arm in ('base','filtered'):
            initial=tuple([-1]*cfg['visible_symbols']);c=cfg['ciphertext'];root=[];children=set();terminals=set()
            for width in model.lengths.get('',[]):
                if width>len(c):continue
                for idx in model.by_shape.get(('',equality_signature(c[:width])),[]):
                    r=model.compiler.records[idx];k=extend_injection(initial,c[:width],r['emission'],model.unit_ids)
                    if k is None:continue
                    if domains is not None and any(v>=0 and v not in domains[j] for j,v in enumerate(k)):continue
                    if mask is not None and idx not in mask.get((0,''),set()):continue
                    terminal=width==len(c) and not r['outgoing_prefix']
                    root.append(dict(record=idx,end=width,outgoing_prefix=r['outgoing_prefix'],mapping=list(k),terminal=terminal))
                    if terminal:terminals.add(k)
                    else:children.add((width,r['outgoing_prefix'],k))
            savegz(out/'root_edges.jsonl.gz',root)
            dump(out/'root_summary.json',dict(labelled_edges=len(root),distinct_children=len(children),distinct_terminal_keys=len(terminals),no_child_expansion=True,reference_compared=False))
        def checkpoint(expanded,graph):
            savegz(out/f'checkpoint_{expanded:06d}.jsonl.gz',[graph]);budget()
        extra=dict(domains=domains,allowed_records=mask) if arm=='filtered' else {}
        result=model.search(cfg['ciphertext'],initial_map,cfg['max_states'],cfg['max_edges'],max(0,cfg['key_phase_seconds']-(time.perf_counter()-start)),checkpoint,**extra)
        savegz(out/'graph.jsonl.gz',[result['graph']]);savegz(out/'accepted_keys.jsonl.gz',result['accepted_keys']);summary=result['summary']
    summary=dict(utc=datetime.now(timezone.utc).isoformat(),arm=arm,**summary,phase_seconds=time.perf_counter()-start,source_reference_compared=False)
    dump(out/'summary.json',summary);budget();print(summary)

def budget():
    assert sum(p.stat().st_size for p in Path('results/E745').rglob('*') if p.is_file())<268435456
