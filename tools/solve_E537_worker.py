from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from src.statistics.unit_table_propagation import solve
identity=sys.argv[1];core=load(f'results/E536/v1/{identity}_solver_input.json');p=load('data/metadata/E537_preregistration.json')
dump(Path(f'results/E537/v1/{identity}_raw_result.json'),solve(core['queries'],core['dictionary'],p['node_cap'],p['solution_cap'],p['child_seconds'],p['table_row_cap']))
