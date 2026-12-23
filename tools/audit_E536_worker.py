from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E376_joint_lexical_constraints import solve
identity=sys.argv[1];o=Path('results/E536/v1');core=load(o/f'{identity}_solver_input.json')
dump(o/f'{identity}_independent_backtrack.json',solve(core['queries'],core['dictionary'],256,10000))
