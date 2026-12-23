from pathlib import Path
from datetime import datetime,timezone
from itertools import product
import sys,time,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.junction_local_alignment import align_masked,evaluate_pair,summarize
from tests.test_junction_local_alignment import JunctionLocalAlignmentTests

def brute(source,target,chars,gaps):
    # Enumerate operation paths, no memoization/dynamic recurrence.
    stack=[(0,0,0)];best=None;count=0;n,m=len(source),len(target)
    while stack:
        i,j,cost=stack.pop()
        if best is not None and cost>best:continue
        if (i,j)==(n,m):
            if best is None or cost<best:best=cost;count=1
            elif cost==best:count+=1
            continue
        if i<n and j<m and source[i]==target[j]:stack.append((i+1,j+1,cost))
        if i<n and j<m and source[i]!=target[j] and i in chars:stack.append((i+1,j+1,cost+1))
        if i<n and i in chars:stack.append((i+1,j,cost+1))
        if j<m and i in gaps:stack.append((i,j+1,cost+1))
    return best,count

def main():
    start=time.perf_counter();reg=load('data/metadata/E724_preregistration.json')
    for n in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E724_'+n+'.json')['bindings'])
    out=Path('results/E724/v1');assert not out.exists();out.mkdir(parents=True)
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(JunctionLocalAlignmentTests);tested=unittest.TextTestRunner(verbosity=2).run(suite);assert tested.wasSuccessful()
    strings=[''.join(x) for n in range(4) for x in product('ab',repeat=n)];qualified=[]
    for source in strings:
        n=len(source)
        for target in strings:
            for cm in range(1<<n):
                chars={i for i in range(n) if cm>>i&1}
                for gm in range(1<<(n+1)):
                    gaps={i for i in range(n+1) if gm>>i&1};distance,count=brute(source,target,chars,gaps);actual=align_masked(source,target,chars,gaps)
                    assert actual['minimum_cost']==distance and int(actual['minimum_path_count'])==count
                    assert actual['status']==('COMPLETE' if distance is not None else 'INCOMPATIBLE')
                    qualified.append(dict(source=source,target=target,character_mask=cm,gap_mask=gm,minimum_cost=distance,minimum_path_count=str(count)))
    assert len(qualified)==reg['fixture_questions']==17550;savegz(out/'exhaustive_qualification.jsonl.gz',qualified)
    dump(out/'qualification_receipt.json',dict(all_complete=True,fixtures=tested.testsRun,brute_questions=len(qualified),strings=len(strings),before_natural_pair_evaluation=True,seconds=time.perf_counter()-start))
    with gzip.open('results/E723/v1/outer_token_pairs.jsonl.gz','rt',encoding='utf8') as f:pairs=[json.loads(x) for x in f]
    records=[]
    for i,pair in enumerate(pairs):
        records.append(evaluate_pair(pair,reg['max_cells_per_pair_model']))
        if i%256==0:
            dump(out/'progress.json',dict(completed=i+1,total=len(pairs),seconds=time.perf_counter()-start));print('pair',i+1,'of',len(pairs),flush=True)
        assert time.perf_counter()-start<reg['phase_seconds']
    savegz(out/'pair_alignments.jsonl.gz',records);s=summarize(records);dump(out/'summary.json',s)
    examples={}
    for cls in sorted({r['pair_class'] for r in records if r['pair_class']!='INCOMPLETE'}):
        examples[cls]=[r for r in records if r['pair_class']==cls and (r['models']['B2']['status']=='INCOMPATIBLE' or r['models']['B2']['status']=='COMPLETE' and not r['models']['B2']['at_global_minimum'])][:5]
    dump(out/'first_B2_failure_examples.json',examples)
    assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_byte_cap']
    dump(out/'run_receipt.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=tested.testsRun,brute_questions=len(qualified),source_pairs=len(pairs),model_questions=len(pairs)*8,seconds=time.perf_counter()-start,no_native_or_model_fit=True))
    print(dict(HJ2=s['HJ2'],failures=s['HJ2_failure_pair_ids'],nontrivial_unflagged=s['nonidentical_unflagged_protected_core_B2_exists'],seconds=time.perf_counter()-start))
if __name__=='__main__':main()
