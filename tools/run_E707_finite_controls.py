from pathlib import Path
from datetime import datetime,timezone
import random,sys,time,json,unittest,copy
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unlocalized_cribs import solve_crib_associations
sys.path.insert(0,str(Path.cwd()/'tests'))
from test_unlocalized_cribs import req
cfg=load('data/metadata/E707_preregistration.json');verify_bindings(cfg['bindings']);verify_bindings(load('data/metadata/E707_code_freeze.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_unlocalized_cribs.py');test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful()
out=Path('results/E707/v1');out.mkdir(parents=True,exist_ok=False);rng=random.Random(cfg['seed']);cases=[]
for i in range(cfg['cases']):
    a=rng.randrange(2,5);alphabet=list('ABCD'[:a]);rows=[dict(id='r'+str(j),units=['u'+str(rng.randrange(a)) for _ in range(rng.randrange(1,6))]) for j in range(rng.randrange(1,3))];clues=[]
    for j in range(rng.randrange(1,3)):
        c=dict(id='c'+str(j),forms=[''.join(rng.choice(alphabet) for _ in range(rng.randrange(1,4))) for _ in range(rng.randrange(1,3))],allowed_placements=None)
        if rng.random()<.6:c['allowed_placements']=[dict(row_id=r['id'],start=s) for r in rows for s in range(len(r['units'])) if rng.random()<.45]
        clues.append(c)
    cases.append(dict(case=i,request=dict(alphabet=alphabet,rows=rows,clues=clues,distinct_rows=bool(rng.randrange(2)))))
dump(out/'all_base_requests.json',cases)
started=time.monotonic();n=0
with (out/'all_case_results.jsonl').open('x',encoding='utf8',newline='\n') as stream:
    for c in cases:
        if time.monotonic()-started>cfg['phase_seconds'] or stream.tell()>cfg['output_byte_cap']:break
        q=c['request'];relaxed=copy.deepcopy(q)
        for clue in relaxed['clues']:clue['allowed_placements']=None
        r=dict(case=c['case'],base_request=q,base_result=solve_crib_associations(q,cfg['max_nodes']),relaxed_request=relaxed,relaxed_result=solve_crib_associations(relaxed,cfg['max_nodes']))
        stream.write(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n');stream.flush();n+=1
examples=[]
def example(name,q,cap=100000):examples.append(dict(name=name,request=q,result=solve_crib_associations(q,cap)))
example('WRONG_SAME_PATTERN',req(['xyxy'],[['ABAB','CDCD']]))
example('UNKNOWN_ROWS',req(['xyx','xzx'],[['ABA'],['ACA']],True))
q=req(['xyx','xzx'],[['ABA'],['ACA']],True);q['clues'][0]['allowed_placements']=[dict(row_id='r0',start=0)];example('ONE_ROW_SUPPORTED',q)
q=req(['xyx','xzx'],[['ABA'],['BCB']],True)
for j,c in enumerate(q['clues']):c['allowed_placements']=[dict(row_id='r'+str(j),start=0)]
example('GLOBAL_CONFLICT',q)
example('DUPLICATE_SPELLING',req(['xy'],[['AB','AB']]))
q=req(['xyx','zw'],[['ABA']]);q['clues'][0]['allowed_placements']=[dict(row_id='r0',start=0)];example('ONE_PARTIAL_TWO_FULL',q)
q=req(['xyxy'],[['ABAB','CDCD']])
for cap in [0,1,2]:example('CENSOR_'+str(cap),q,cap)
dump(out/'fixed_examples.json',examples);dump(out/'run_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),fixtures=test.testsRun,completed_pairs=n,planned_pairs=len(cases),unrun_pairs=len(cases)-n,seconds=time.monotonic()-started,generated_output_bytes=sum(p.stat().st_size for p in out.iterdir() if p.is_file()),no_historical_input=True));print(dict(completed_pairs=n,fixtures=test.testsRun,examples=len(examples)))
