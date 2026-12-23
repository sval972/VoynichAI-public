from pathlib import Path
import sys,time,random,itertools,collections,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.fixed_length_support import compile_fixed_lengths,decide_fixed_length_tables
p=load('data/metadata/E643_preregistration.json');code=load('data/metadata/E643_code_freeze.json');verify_bindings(p['bindings']);verify_bindings(code['bindings']);out=Path('results/E643/v1');out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir();start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(code['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==code['fixtures'];counts=collections.Counter();batch=[];paths=[];models=questions=0;truth=[]
def flush():
    if not batch:return
    path=out/'batches'/('batch_'+str(len(paths)).zfill(3)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(models=models,questions=questions,counts=dict(counts),seconds=time.monotonic()-start));print(dict(models=models,questions=questions),flush=True)
def cases():
    for old in load('results/E598/v1/models.json'):yield dict(case_id=old['model_id'],kind='ORIGINAL_E598',spec=old['spec'],profiles=[list(v) for v in itertools.product([1,2],repeat=3)])
    rng=random.Random(643);configs=list(itertools.product([23,26,27,37],[59,242],[0,1,2,4,8,'ALL']))
    for pair in range(1000):
        M,A,k=configs[pair%len(configs)];k=M if k=='ALL' else k;units=list(range(M));atoms=[chr(0xea00+i) for i in range(A)];twos=set(rng.sample(units,k));lengths=[2 if u in twos else 1 for u in units];key={u:atoms[M]+atoms[u] if u in twos else atoms[u] for u in units};words=[rng.choices(units,k=rng.randint(1,8)) for j in range(3)];groups=[]
        for j in range(4):
            raw=''.join(key[u] for u in words[j%3]);decoy=(atoms[0] if raw[0]!=atoms[0] else atoms[1])+raw[1:];groups.append([raw,decoy])
        for negative in [False,True]:
            cid='SCALE_'+str(2*pair+int(negative)).zfill(4);raw=key[0];other=(atoms[0] if raw[0]!=atoms[0] else atoms[1])+raw[1:];s=dict(unit_inventory=units,atom_alphabet=atoms,max_codeword_length=2,plaintext_words=[[0]] if negative else words,observed_option_groups=[[raw],[other]] if negative else groups);truth.append(dict(case_id=cid,expected_status='IMPOSSIBLE' if negative else 'POSSIBLE',one_full_key=None if negative else [[u,key[u]] for u in units],contradictory_raws=[raw,other] if negative else None));yield dict(case_id=cid,kind='SOURCEFREE_SCALE',spec=s,profiles=[lengths])
for c in cases():
    if time.monotonic()-start>=p['producer_seconds'] or Path(p['stop_marker']).exists():break
    s=c['spec'];outputs=[]
    for lengths in c['profiles']:
        t=compile_fixed_lengths(s,lengths,max_seconds=p['compiler_seconds']);assert t['status']=='COMPLETE';groups=[] if t['profile_capacity_impossible'] else [[r['bindings'] for r in g['rows']] for g in t['tables']];r=decide_fixed_length_tables(s['unit_inventory'],s['atom_alphabet'],groups,lengths,max_codeword_length=s['max_codeword_length'],max_seconds=p['decision_seconds'],max_nodes=p['max_nodes'],max_states=p['max_states']);outputs.append(dict(unit_lengths=lengths,compilation=t,result=r));counts[r['status']]+=1;questions+=1
    batch.append(dict(case_id=c['case_id'],kind=c['kind'],spec=s,profiles=outputs));models+=1
    if models%250==0:flush()
flush();savegz(out/'scale_truth_AUDIT_ONLY.jsonl.gz',truth);assert sum(q.stat().st_size for q in out.rglob('*') if q.is_file())<p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if questions==p['total_questions'] else 'CENSORED',models=models,questions=questions,counts=dict(counts),batches=paths,fixtures=tr.testsRun,no_native_or_real_controls=True,seconds=time.monotonic()-start))
