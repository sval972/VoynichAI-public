"""Exclusive creation from retained, scoped metadata-record infrastructure."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['prepare_LR137_search.py','check_LR137_candidates.py','freeze_LR137_code.py','freeze_LR137_evidence.py']:
    text=(R/'tools'/name).read_text(encoding='utf8').replace('LR137','LR138')
    with (R/'tools'/name.replace('LR137','LR138')).open('x',encoding='utf8') as f:f.write(text)
old=(R/'tools/audit_LR137_final.py').read_text(encoding='utf8')
tail=old[old.index('def read(p):'):].replace('LR137','LR138').replace('1<=len(calls)<=4','1<=len(calls)<=3')
header='''"""LR138 separate record audit; producer never imported."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR138_reference import reference,reference_first
'''
with (R/'tools/audit_LR138_final.py').open('x',encoding='utf8') as f:f.write(header+tail)
print('LR138 preparation/check/freeze/audit scaffolds created; no source calls')
