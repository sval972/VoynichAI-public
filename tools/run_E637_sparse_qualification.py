from pathlib import Path
import sys,time,random,io,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.word_pattern_support import compile_tables,PatternCache
from src.statistics.sparse_expansion_tables import decide_sparse_tables
p=load('data/metadata/E637_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E637_code_freeze.json')['bindings'])
out=Path('results/E637/v1');out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir();start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_sparse_expansion_tables','tests.test_finite_support_table_decision','tests.test_finite_support_table_bitset_decision']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful()
cache=PatternCache();counts=collections.Counter();batch=[];paths=[];models=questions=0;truth=[]
def flush():
    if not batch:return
    path=out/'batches'/('batch_'+str(len(paths)).zfill(3)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(models=models,questions=questions,counts=dict(counts),seconds=time.monotonic()-start));print(dict(models=models,questions=questions,counts=dict(counts)),flush=True)
def cases():
    for old in load('results/E598/v1/models.json'):
        spec=dict(old['spec']);spec['atom_alphabet']=spec['atom_alphabet']+['2'] if old['mode']=='BINARY' else spec['atom_alphabet'];r=compile_tables(spec,cache);assert r['status']=='COMPLETE' and not r['original_capacity_impossible']
        yield dict(case_id='SMALL_'+old['model_id'],kind='DERIVED_SOURCEFREE_A3',original_model_id=old['model_id'],literal_spec=spec,table_spec=dict(unit_inventory=spec['unit_inventory'],atom_alphabet=spec['atom_alphabet'],max_codeword_length=2,groups=[[row['bindings'] for row in t['rows']] for t in r['tables']]))
    rng=random.Random(637)
    for i in range(2000):
        M=[23,26,27,37][i%4];A=[59,242][(i//4)%2];units=list(range(M));atoms=[chr(0xe400+j) for j in range(A)];v=rng.sample(atoms,M);key=dict(zip(units,v));mode=i%4
        if mode==1:key[0]=atoms[-1]+key[0]
        groups=[]
        for j in range(6):
            us=sorted(rng.sample(units,1+j%4));groups.append([[[u,key[u]] for u in us]])
        expected={0:'POSSIBLE',1:'POSSIBLE'}
        if mode==1:groups.append([[[0,key[0]]]]);expected[0]='IMPOSSIBLE'
        elif mode==2:groups.extend([[[[0,atoms[0]+atoms[1]]]],[[[1,atoms[2]+atoms[3]]]]]);expected={0:'IMPOSSIBLE',1:'IMPOSSIBLE'}
        elif mode==3:groups.extend([[[[0,atoms[0]]]],[[[0,atoms[1]]]]]);expected={0:'IMPOSSIBLE',1:'IMPOSSIBLE'}
        cid='SCALE_'+str(i).zfill(4);truth.append(dict(case_id=cid,mode=mode,expected_status_by_K=expected,planted_full_key=[[u,key[u]] for u in units]))
        yield dict(case_id=cid,kind='SOURCEFREE_SCALE',mode=mode,table_spec=dict(unit_inventory=units,atom_alphabet=atoms,max_codeword_length=2,groups=groups))
for c in cases():
    if time.monotonic()-start>=p['phase_seconds'] or Path(p['stop_marker']).exists():break
    c['results_by_K']={str(K):decide_sparse_tables(**c['table_spec'],max_expanded_units=K,max_nodes=p['nodes_per_question'],max_states=p['states_per_question'],max_seconds=p['seconds_per_question']) for K in p['K_values']}
    for r in c['results_by_K'].values():counts[r['status']]+=1;questions+=1
    batch.append(c);models+=1
    if models%250==0:flush()
flush();savegz(out/'scale_truth_AUDIT_ONLY.jsonl.gz',truth);dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if questions==p['supported_questions'] else 'CENSORED',models=models,questions=questions,counts=dict(counts),batches=paths,fixtures=tr.testsRun,canonical_patterns=len(cache.entries),seconds=time.monotonic()-start,no_real_tables=True,no_control_teacher_parsed=True));assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<p['max_artifact_bytes']
