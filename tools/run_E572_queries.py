from pathlib import Path
import sys,time,itertools,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.partial_family_reading_queries import reading_query
from src.statistics.partial_inverse_code_families import infer_families
p=load('data/metadata/E572_preregistration.json');verify_bindings(p['bindings'])
out=Path('results/E572/v1');out.mkdir(parents=True,exist_ok=False)
stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromNames(['tests.test_partial_family_reading_queries','tests.test_partial_inverse_code_families','tests.test_unit_expansion_crib']);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==36
families={r['case_id']:r['result'] for path in load('results/E571/v1/summary.json')['case_batches'] for r in load(path)}
(out/'case_batches').mkdir();started=time.monotonic();batch=[];paths=[];counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);query_count=0;cases=0;nodes=0
def compact(q):
    global query_count,nodes
    query_count+=1;counts[q['status']]+=1;nodes+=q['local_nodes']
    fields=['status','witness','local_calls','local_nodes','incomplete_cover_or_local_search']
    r={k:q[k] for k in fields}
    if q['incomplete_cover_or_local_search']:r['local_diagnostics']=q['local_diagnostics']
    return r
def save():
    global batch
    if not batch:return
    path=out/'case_batches'/('batch_'+str(len(paths)).zfill(3)+'.json');dump(path,batch);paths.append(path.as_posix());batch=[]
for spec in load('results/E570/v1/matrix_inputs.json'):
    if time.monotonic()-started>=p['max_seconds']:break
    f=families[spec['case_id']];words=f['plaintext_wordtypes'];raws=f['observed_wordtypes']
    def ask(q):return compact(reading_query(f,spec['unit_inventory'],spec['atom_alphabet'],q,**p['bounds']))
    marginal=[dict(raw_type_index=ri,word_index=wi,query=ask([(w,raw)])) for ri,raw in enumerate(raws) for wi,w in enumerate(words)]
    joint=[dict(word_indices=list(indices),query=ask([(words[i],raw) for i,raw in zip(indices,spec['observed_occurrences'])])) for indices in itertools.product(range(len(words)),repeat=len(spec['observed_occurrences']))]
    batch.append(dict(case_id=spec['case_id'],marginals=marginal,joint_vectors=joint,base_feasibility=ask([])));cases+=1
    if len(batch)==p['checkpoint_every']:save();dump(out/'progress.json',dict(cases=cases,seconds=time.monotonic()-started));print(dict(cases=cases,queries=query_count,seconds=time.monotonic()-started),flush=True)
save()
demo_words=[[0],[1],[2],[0,2]];demo_raw=['0','01','1','01'];demo=infer_families(demo_words,demo_raw,[0,1,2],['0','1'])
vectors=[dict(words=[list(w) for w in words],query=compact(reading_query(demo,[0,1,2],['0','1'],list(zip(words,demo_raw)),**p['bounds']))) for x,y in itertools.product([[1],[0,2]],repeat=2) for words in [[[0],x,[2],y]]]
restricted=dict(demo);restricted['families']=[f for f in demo['families'] if f['bindings']==[[0,'0'],[2,'1']]];restricted['status']='CENSORED'
dump(out/'fixed_extension_demo.json',dict(family_cover=demo,restricted_subcover=restricted,added_reading=compact(reading_query(restricted,[0,1,2],['0','1'],[([1],'01')],**p['bounds'])),four_shared_vectors=vectors))
dump(out/'summary.json',dict(status='COMPLETE' if cases==1536 and counts['UNKNOWN_CENSORED']==0 else 'CENSORED',cases=cases,case_batches=paths,query_count=query_count,query_status_counts=counts,local_equation_nodes=nodes,seconds=time.monotonic()-started,P1='PASS_36_FIXTURES',no_native_or_natural_corpus=True))
print(load(out/'summary.json'))
