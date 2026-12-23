from pathlib import Path
import sys,json,gzip,unittest,random,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.bounded_lexical_omissions import extend_with_omissions
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E665_'+n+'.json')['bindings'])
p=load('data/metadata/E665_preregistration.json');out=Path('results/E665/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False)
tr=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_bounded_lexical_omissions.py'));assert tr.wasSuccessful()
start=time.monotonic();N=0;parity=0;stopped=False
with (out/'primary_budget_cases.jsonl.gz').open('wb') as f:
    with gzip.GzipFile(fileobj=f,mode='wb',mtime=0) as g:
        for base in read('results/E664/v1/QUALIFICATION/all_cases.jsonl.gz'):
            if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:stopped=True;break
            for B in range(len({tuple(w) for w in base['words']})+1):
                r=extend_with_omissions(base['words'],base['dictionary'],[0,1],['a','b'],2,base['seed'],B)
                if B==0:assert r['status']==base['result']['status'] and r['final_bindings']==base['result']['final_bindings'];parity+=1
                row=dict(case_id=f'Q{N:06}',base_case_id=base['case_id'],B=B,result=r);g.write((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'));N+=1
branch=[];rngs={1:random.Random(665104),4:random.Random(665404)}
if not stopped:
    for base in read('results/E664/v1/LENGTH_BRANCH_QUALIFICATION/all_cases.jsonl.gz'):
        if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:stopped=True;break
        B=rngs[base['L']].randrange(len({tuple(w) for w in base['words']})+1)
        r=extend_with_omissions(base['words'],base['dictionary'],[0,1],['a','b'],base['L'],base['seed'],B)
        branch.append(dict(base_case_id=base['case_id'],B=B,result=r))
from tools.run_positional_inventory import savegz
savegz(out/'length_branch_budget_cases.jsonl.gz',branch)
dump(out/'summary.json',dict(status='CENSORED' if stopped else 'COMPLETE',fixtures=tr.testsRun,primary_questions=N,branch_questions=len(branch),B0_parity_cases=parity,seconds=time.monotonic()-start))
assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
print(dict(primary=N,branch=len(branch),parity=parity,stopped=stopped))

