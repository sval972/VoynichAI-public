from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E376_joint_lexical_constraints import solve
identity=sys.argv[1];assert identity in ['CANONICAL','HASH_00','HASH_01','HASH_02'];o=Path('results/E534/v1');inp=load(o/f'{identity}_solver_input.json');start=time.monotonic();r=solve(inp['queries'],inp['dictionary'],inp['solution_cap'],inp['node_cap']);target=o/f'{identity}_raw_solver_result.json';assert not target.exists();dump(target,dict(result=r,seconds=time.monotonic()-start,only_surrogate_queries_dictionary_caps_read=True));print(dict(presentation=identity,status=r['status'],solutions=r['solution_count_found'],seconds=time.monotonic()-start),flush=True)
