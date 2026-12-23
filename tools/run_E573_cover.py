from pathlib import Path
import sys,time,itertools,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.finite_cylinder_cover import cylinder_covered,compare_unions
p=load('data/metadata/E573_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E573/v1');out.mkdir(parents=True,exist_ok=False)
stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_finite_cylinder_cover'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==14
started=time.monotonic();units=[0,1,2];values=['v0','v1','v2','v3'];partial=[]
for size in range(4):
    for selected in itertools.combinations(units,size):
        for sequence in itertools.permutations(values,size):partial.append([[u,v] for u,v in zip(selected,sequence)])
full=[k for k in partial if len(k)==3];targets=[[],[[]]]+[[[[0,v]]] for v in values]+[[[[u,v]] for v in values] for u in units]+[[[[u,v]] for u in units] for v in values]+[full,[[[0,'v0']],[[1,'v1']]],[full[0]]]
assert len(partial)==73 and len(targets)==16
rows=[dict(source_index=i,target_index=j,result=cylinder_covered(source,cover,units,values,max_nodes=p['bounds']['max_nodes'])) for i,source in enumerate(partial) for j,cover in enumerate(targets)]
dump(out/'tiny_matrix.json',dict(units=units,values=values,partial_maps=partial,target_covers=targets,rows=rows))
left={r['case_id']:[f['bindings'] for f in r['result']['families']] for path in load('results/E571/v1/summary.json')['case_batches'] for r in load(path)};right={r['case_id']:r['result']['keys'] for path in load('results/E570/v1/summary.json')['case_batches'] for r in load(path)}
(out/'case_batches').mkdir();batch=[];paths=[];cases=0;nodes=0;unknown=0
def save():
    global batch
    if not batch:return
    path=out/'case_batches'/('batch_'+str(len(paths)).zfill(3)+'.json');dump(path,batch);paths.append(path.as_posix());batch=[]
for case in range(1536):
    if time.monotonic()-started>=p['max_seconds']:break
    result=compare_unions(left[case],right[case],units,['0','1','00','01','10','11'],**p['bounds']);batch.append(dict(case_id=case,result=result));cases+=1;unknown+=int(result['status']=='UNKNOWN_CENSORED');nodes+=sum(c['result']['nodes'] for c in result['checks'])
    if len(batch)==p['checkpoint_every']:save();dump(out/'progress.json',dict(cases=cases,seconds=time.monotonic()-started));print(dict(cases=cases,seconds=time.monotonic()-started),flush=True)
save();dump(out/'summary.json',dict(status='COMPLETE' if cases==1536 and unknown==0 else 'CENSORED',cases=cases,case_batches=paths,tiny_decisions=len(rows),tiny_censored=sum(r['result']['status']=='UNKNOWN_CENSORED' for r in rows),comparison_nodes=nodes,seconds=time.monotonic()-started,P1='PASS_14_FIXTURES'));print(load(out/'summary.json'))
