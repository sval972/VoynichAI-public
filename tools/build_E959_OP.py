from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E959_io as io
from tools.E959_qualification_helpers import hand_cases,hand_expected
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
assert io.read(r['main_spec_path'])==dict(version='E959_GRID_V1',max_n=6,policies=[[1,6],[2,6],[1,2],[2,3]],expected_questions=74648,expected_reference_mask_visits=2171624)
paths=sorted(p.relative_to(R).as_posix()for p in(R/'tools').glob('*E959*.py'))
for p in paths:ast.parse((R/p).read_text('utf8'))
io.write('data/metadata/E959_hand_expectations.json',dict(utc=io.now(),cases=hand_cases(),expected=hand_expected(),declared_before_kernel_qualification=True));io.write(io.BASE+'/build_check.json',dict(status='PASS',code_bindings={p:io.sha(p)for p in paths},main_spec_unchanged=True,no_kernel_or_main_grid_execution=True));print('E959 syntax/spec and hand expectation declaration prepared without running math kernels.')
