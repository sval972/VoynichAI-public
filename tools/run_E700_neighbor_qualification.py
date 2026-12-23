from pathlib import Path
from itertools import permutations
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.teacher_key_neighbors import one_move_neighbors
for n in ['preregistration','transfer_code_freeze']:verify_bindings(load('data/metadata/E700_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_teacher_key_neighbors.py');assert suite.countTestCases()==12 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();teachers=pairs=0
for A in range(1,6):
    for n in range(1,A+1):
        keys=list(permutations(range(A),n))
        for teacher in keys:
            expected=[]
            for alternative in keys:
                changed=[i for i,(a,b) in enumerate(zip(teacher,alternative,strict=True)) if a!=b];accepted=len(changed)==1 and alternative[changed[0]] not in teacher
                if len(changed)==2:
                    i,j=changed;accepted=alternative[i]==teacher[j] and alternative[j]==teacher[i]
                if accepted:expected.append(alternative)
                pairs+=1
            assert one_move_neighbors(teacher,A)==expected;teachers+=1
out=Path('results/E700/v1/NEIGHBOR_QUALIFICATION');out.mkdir(parents=True,exist_ok=False);dump(out/'summary.json',dict(all_complete=True,fixtures=12,teacher_keys=teachers,exhaustive_alternative_pairs=pairs,all_and_only_distinct_one_move_neighbors=True,before_new_source_preparation=True));print(load(out/'summary.json'))
