from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
s=load('results/E201/v1/summary.json')
print({'validation':load('results/E201/v1/validation.json'),'overwrites':s['reverse_different_letter_overwrites'],'counterexample_counts':{k:len(v) for k,v in s['counterexamples'].items()},'examples':s['counterexamples']['v1_ambiguity'][:3],'minimum_v2_safe_per_pair':min(x['v2_safe'] for x in s['per_pair']),'per_pair_choices':len(s['per_pair'])})
