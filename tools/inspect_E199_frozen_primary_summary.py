from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
s=load('results/E199/v1/summary.json');print({k:v for k,v in s.items() if k not in ('scenarios','paired_correctness_changes')})
for k,z in s['scenarios'].items():print(k,z['correct_base_ID_queries'],z['scorable_queries'])
