"""Only minimal anonymous cipher/model input and pinned software manifests."""
from pathlib import Path
from datetime import datetime,timezone
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.relaxed_key_domains import RelaxedKeyDomains
from src.statistics.boolean_path_key import encode,extract_key_path
from src.statistics.pinned_sat_adapter_no_proof import solve_cnf
safe=load('data/metadata/E749_worker_input_freeze.json');verify_bindings(safe['bindings']);verify_bindings(load('data/metadata/E747_installation_freeze_v2.json')['bindings']);assert load('results/E748/v1/backend_gate.json')['ready_for_separately_registered_fresh_positive_control']
cfg=load('data/processed/E749/search_input.json');assert cfg['solver_seconds']==120 and cfg['solver_conflicts']==1000000 and cfg['relax_seconds']==90 and cfg['relax_edges']==1000000 and cfg['relax_states']==10000 and cfg['max_variables']==1100000 and cfg['max_clauses']==8000000 and cfg['compile_encode_seconds']==180
out=Path('results/E749/v1/unknown');assert not out.exists();out.mkdir();start=time.perf_counter()
dump(out/'started.json',dict(utc=datetime.now(timezone.utc).isoformat(),input_sha256=sha('data/processed/E749/search_input.json'),initial_key_supplied=False,source_reference_compared=False,solver='g4',proof_logging=False))
model=RelaxedKeyDomains(cfg['words'],cfg['rules'],cfg['plaintext_alphabet']);assert model.compiler.receipt['transition_sha256']==safe['expected_compiler_transition_sha256'];dump(out/'compiler_receipt.json',model.compiler.receipt);savegz(out/'compiler_records.jsonl.gz',model.compiler.records)
prop=model.propagate(cfg['ciphertext'],max_states=cfg['relax_states'],max_edges=cfg['relax_edges'],max_passes=1,seconds_cap=max(0,cfg['relax_seconds']-(time.perf_counter()-start)));savegz(out/'propagation.jsonl.gz',[prop]);graphs=[s['graph'] for s in prop['steps'] if s['kind']=='GRAPH']
dump(out/'graph_checkpoint.json',dict(utc=datetime.now(timezone.utc).isoformat(),complete_graphs=len(graphs),propagation_status=prop['status'],propagation_reason=prop['reason'],seconds=time.perf_counter()-start,no_key_count=True))
if not graphs:
    dump(out/'summary.json',dict(status='NOT_READY_NO_COMPLETE_GRAPH',reason=prop['reason'],solver_calls=0,exact_key_count=None,phase_seconds=time.perf_counter()-start));print('NOT_READY_NO_COMPLETE_GRAPH');raise SystemExit(0)
graph=graphs[0];assert graph['complete'];m=cfg['visible_symbols'];a=len(cfg['plaintext_alphabet']);variables=m*a+len(graph['states'])+graph['edge_count'];estimated_clauses=m*(1+a*(a-1)//2)+a*m*(m-1)//2+len(graph['states'])+1+sum(1+int(e['to'] is not None)+len(e['assignments']) for es in graph['edges'] for e in es)
if variables>cfg['max_variables'] or estimated_clauses>cfg['max_clauses'] or time.perf_counter()-start>=cfg['compile_encode_seconds']:
    dump(out/'summary.json',dict(status='NOT_READY_ENCODING_CAP',variables=variables,clauses=estimated_clauses,solver_calls=0,exact_key_count=None,phase_seconds=time.perf_counter()-start));print('NOT_READY_ENCODING_CAP');raise SystemExit(0)
encoded=encode(graph,m,a,len(cfg['ciphertext']));assert len(encoded['variables'])==variables and len(encoded['clauses'])==estimated_clauses;savegz(out/'encoded.jsonl.gz',[encoded]);del prop
assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<536870912
elapsed=time.perf_counter()-start;dump(out/'encoding_checkpoint.json',dict(utc=datetime.now(timezone.utc).isoformat(),variables=variables,clauses=estimated_clauses,seconds=elapsed))
if elapsed>=cfg['compile_encode_seconds']:
    dump(out/'summary.json',dict(status='NOT_READY_ENCODING_TIME',solver_calls=0,exact_key_count=None,phase_seconds=elapsed));print('NOT_READY_ENCODING_TIME');raise SystemExit(0)
answer=solve_cnf(encoded['clauses'],variables,seconds=cfg['solver_seconds'],conflicts=cfg['solver_conflicts']);savegz(out/'solver_answer.jsonl.gz',[answer]);accepted=[]
if answer['status']=='SAT':
    key,path=extract_key_path(encoded,answer['model'],graph);records=[model.compiler.records[graph['edges'][node][ordinal]['record']] for node,ordinal in path];witness=dict(words=[r['word'] for r in records],rule_ids=[r['rule_id'] for r in records],emissions=[r['emission'] for r in records],cipher_spans=[[graph['states'][node][0],graph['edges'][node][ordinal]['end']] for node,ordinal in path],output=''.join(r['emission'] for r in records));assert witness['output']==''.join(cfg['plaintext_alphabet'][key[c]] for c in cfg['ciphertext']);accepted=[dict(mapping=key,path=path,witness=witness)];status='ONE_VALID_KEY_CANDIDATE_REQUIRES_INDEPENDENT_AUDIT'
elif answer['status']=='UNKNOWN':status='SEARCH_INSUFFICIENT'
else:status='UNVERIFIED_NEGATIVE_CONTRADICTS_KNOWN_CONTROL'
savegz(out/'accepted_key.jsonl.gz',accepted)
dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),status=status,solver_status=answer['status'],solver_calls=1,variables=variables,clauses=estimated_clauses,complete_candidate_keys=len(accepted),exact_key_count=None,uniqueness_not_established=True,reference_compared=False,compiler_graph_encode_seconds=elapsed,solver_seconds=answer['seconds'],phase_seconds=time.perf_counter()-start,graph_states=len(graph['states']),graph_edges=graph['edge_count']))
assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<536870912;print(dict(status=status,variables=variables,clauses=estimated_clauses,candidates=len(accepted),seconds=time.perf_counter()-start))
