from pathlib import Path
import sys,time,itertools,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.lazy_inverse_reading_decision import decide
p=load('data/metadata/E580_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E580/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_lazy_inverse_reading_decision'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==17
(out/'case_batches').mkdir();paths=[];batch=[];counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);query_count=0;nodes=0;cases=0;started=time.monotonic()
def ask(spec,queries):
    global query_count,nodes
    result=decide(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],queries=queries,max_codeword_length=2,**p['bounds']);counts[result['status']]+=1;query_count+=1;nodes+=result['nodes'];return result
def save():
    global batch
    if not batch:return
    path=out/'case_batches'/('batch_'+str(len(paths)).zfill(3)+'.json');dump(path,batch);paths.append(path.as_posix());batch=[]
for spec in load('results/E570/v1/matrix_inputs.json'):
    if time.monotonic()-started>=p['max_seconds']:break
    words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));base=ask(spec,[]);marginal=[dict(raw_type_index=ri,word_index=wi,result=ask(spec,[(w,raw)])) for ri,raw in enumerate(raws) for wi,w in enumerate(words)];joint=[dict(word_indices=list(indices),result=ask(spec,[(words[wi],raw) for wi,raw in zip(indices,spec['observed_occurrences'])])) for indices in itertools.product(range(len(words)),repeat=len(spec['observed_occurrences']))];batch.append(dict(case_id=spec['case_id'],base_feasibility=base,marginals=marginal,joint_vectors=joint));cases+=1
    if len(batch)==p['checkpoint_every']:save();dump(out/'progress.json',dict(cases=cases,queries=query_count,seconds=time.monotonic()-started));print(dict(cases=cases,queries=query_count,seconds=time.monotonic()-started),flush=True)
save();demo_spec=dict(plaintext_words=[[0],[1],[2],[0,2]],observed_occurrences=['0','01','1','01'],unit_inventory=[0,1,2],atom_alphabet=['0','1']);demo=[]
for a,b in itertools.product([[1],[0,2]],repeat=2):
    queries=[([0],'0'),(a,'01'),([2],'1'),(b,'01')];demo.append(dict(queries=queries,result=ask(demo_spec,queries)))
queries=[([0],'0'),([2],'1'),([1],'01')];demo.append(dict(queries=queries,result=ask(demo_spec,queries)));dump(out/'fixed_demonstrations.json',dict(spec=demo_spec,queries=demo));dump(out/'summary.json',dict(status='COMPLETE' if cases==1536 and counts['UNKNOWN_CENSORED']==0 else 'CENSORED',cases=cases,case_batches=paths,query_count=query_count,query_status_counts=counts,total_nodes=nodes,seconds=time.monotonic()-started,no_family_list_or_prior_answers_loaded=True));print(load(out/'summary.json'))
