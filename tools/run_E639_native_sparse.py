from pathlib import Path
import sys,time,collections,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read
from src.statistics.sparse_expansion_tables import decide_sparse_tables
p=load('data/metadata/E639_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E639_input_freeze.json')['bindings']);check_guard('E639_ANSWERFREE_NATIVE_PREPARATION');out=Path('results/E639/v1/SEARCH');out.mkdir(exist_ok=False);(out/'decisions').mkdir();start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_sparse_expansion_tables','tests.test_finite_support_table_decision','tests.test_finite_support_table_bitset_decision']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==29;counts={str(K):collections.Counter() for K in [0,1]};by_sample={str(n):{str(K):collections.Counter() for K in [0,1]} for n in [18,42]};paths=[]
for item,cid in zip(load('results/E639/v1/INPUT/index.json'),p['case_ids']):
    if time.monotonic()-start>=p['max_seconds'] or Path(p['stop_marker']).exists():break
    c,=read(item['path']);assert c['case_id']==item['case_id']==cid and c['kind']=='NATIVE_ROUTE_UNION';s=c['spec'];results={str(K):decide_sparse_tables(s['unit_inventory'],s['atom_alphabet'],c['groups'],max_codeword_length=s['max_codeword_length'],max_expanded_units=K,max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=p['seconds_per_question']) for K in [0,1]};path=out/'decisions'/(cid+'.json');dump(path,dict(case_id=cid,sample_groups=c['sample_groups'],results_by_K=results,no_old_key_or_teacher_seed=True));paths.append(path.as_posix())
    for K,r in results.items():counts[K][r['status']]+=1;by_sample[str(c['sample_groups'])][K][r['status']]+=1
    dump(out/'progress.json',dict(processed=len(paths),counts_by_K={k:dict(v) for k,v in counts.items()},seconds=time.monotonic()-start));print(dict(case_id=cid,K0=results['0']['status'],K1=results['1']['status'],seconds=time.monotonic()-start),flush=True)
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==32 else 'CENSORED',processed=len(paths),decision_paths=paths,counts_by_K={k:dict(v) for k,v in counts.items()},counts_by_sample_K={n:{k:dict(v) for k,v in ks.items()} for n,ks in by_sample.items()},fixtures=29,seconds=time.monotonic()-start));assert sum(q.stat().st_size for q in Path('results/E639').rglob('*') if q.is_file())<p['max_artifact_bytes']
