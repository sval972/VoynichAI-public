from pathlib import Path
from itertools import product,permutations
import sys,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.repeated_frame_dictionary import enumerate_frames
p=load('data/metadata/E502_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E502/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_repeated_frame_dictionary'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr
values=[''.join(s) for n in [1,2] for s in product('ab',repeat=n)];toys=[];codebooks=0
for ti,spec in enumerate(p['toy_vocabularies']):
 words=[''.join(s) for n in range(1,9) for s in product('ab',repeat=n)] if spec==['ALL_BINARY_LENGTHS_1_TO_8'] else spec
 for direction in p['directions']:
  result=enumerate_frames(words,direction,2);expected=set()
  for vals in permutations(values,4):
   codebooks+=1;a,b,d,c=vals;readings=[a+b+a+c,a+d+a+c] if direction=='FORWARD' else [c+a+b+a,c+a+d+a]
   if all(w in words for w in readings):expected.add(tuple(enumerate(vals)))
  actual={tuple((u,v) for u,v in solution['key']) for solution in result['solutions']};assert result['status']=='COMPLETE' and actual==expected
  toys.append(dict(toy_index=ti,direction=direction,input=words,result=result,complete_codebook_count=360))
dump(o/'toy_cases.json',toys)
inputs=load('results/E501/v1/inputs.json');queries=load('data/metadata/E501_preregistration.json')['queries'];ci=[queries.index(w) for w in ['okol','otol']]
for inp in inputs:
 rows=[inp['oriented_code_routes'][i] for i in ci];expected=[['A1','Q1','A1','B2'],['A1','Q2','A1','B2']]
 if inp['direction']=='REVERSED_UNITS':expected=[list(reversed(row)) for row in expected]
 assert rows==expected
voc=load('results/E377/v1/fitting_vocabularies.json');summaries=[]
for view in p['views']:
 for direction in p['directions']:
  words=[x['word'] for x in voc[view]];r=enumerate_frames(words,direction,**p['bounds']);dump(o/(view+'_'+direction+'.json'),dict(view=view,vocabulary=words,result=r))
  summary=dict(view=view,direction=direction,status=r['status'],local_rows=len(r['local_rows']),keys=r['solutions_found'],decomposition_attempts=r['decomposition_attempts'],join_checks=r['join_checks']);summaries.append(summary);print(summary,flush=True)
dump(o/'summary.json',dict(status='pass_execution',toy_cases=16,codebooks=codebooks,source_cells=256,unique_core_patterns=2,native_cases=summaries,body_seconds=time.monotonic()-start,no_translation=True))
