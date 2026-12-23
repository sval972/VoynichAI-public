from pathlib import Path
import sys,time,collections,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E626_independent_literals import read
from src.statistics.sparse_expansion_tables import decide_sparse_tables
p=load('data/metadata/E638_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E638_schema_amendment_v2.json')['bindings']);verify_bindings(load('data/metadata/E638_input_freeze_v2.json')['bindings']);out=Path('results/E638/v2');assert out.is_dir();(out/'decisions').mkdir();start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_sparse_expansion_tables','tests.test_finite_support_table_decision','tests.test_finite_support_table_bitset_decision']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==29
cases={c['case_id']:c for c in read('results/E638/v2/cases_without_answers.jsonl.gz')};paths=[];counts={str(K):collections.Counter() for K in p['K_values']};by_sample={18:collections.Counter(),42:collections.Counter()};halt=None
for cid in p['case_ids']:
    if time.monotonic()-start>=p['max_seconds'] or Path(p['stop_marker']).exists():break
    c=cases[cid];assert c['kind']=='KNOWN_BLIND_BASE';s=c['spec'];r={str(K):decide_sparse_tables(s['unit_inventory'],s['atom_alphabet'],c['groups'],max_codeword_length=s['max_codeword_length'],max_expanded_units=K,max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=p['seconds_per_question']) for K in p['K_values']}
    path=out/'decisions'/(cid+'.json');dump(path,dict(case_id=cid,sample_groups=c['sample_groups'],results_by_K=r,no_teacher_or_old_key_parsed=True));paths.append(path.as_posix())
    for K,v in r.items():counts[K][v['status']]+=1
    by_sample[c['sample_groups']][r['1']['status']]+=1
    if r['1']['status']=='IMPOSSIBLE':halt='KNOWN_SPARSE_CONTROL_REJECTED'
    dump(out/'progress.json',dict(processed=len(paths),counts={k:dict(v) for k,v in counts.items()},seconds=time.monotonic()-start,halt=halt));print(dict(case_id=cid,K0=r['0']['status'],K1=r['1']['status'],seconds=time.monotonic()-start),flush=True)
    if halt:break
gate=len(paths)==32 and counts['1']=={'POSSIBLE':32} and halt is None
dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(paths)==32 else 'CENSORED',processed=len(paths),counts_by_K={k:dict(v) for k,v in counts.items()},K1_by_sample={str(k):dict(v) for k,v in by_sample.items()},decision_paths=paths,fixtures=29,gate_pass=gate,native_NOTRUN=True,halt=halt,seconds=time.monotonic()-start));assert sum(q.stat().st_size for q in out.rglob('*') if q.is_file())<p['max_artifact_bytes'];assert not halt
