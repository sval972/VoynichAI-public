"""Additive prospective controller binding; never changes the qualified original freeze."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_operations import *
freeze_check()
s=read('data/metadata/E1103_controller_supplement_v1.json')
assert s['actual_source_budget']==0 and s['original_freeze_SHA256']==sha('data/metadata/E1103_code_freeze_v1.json')
for p,h in s['bindings'].items():assert sha(p)==h
print('E1103 prospective controller supplement and original freeze verified; source budget0.')
