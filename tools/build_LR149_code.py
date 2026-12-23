"""Reuse only the frozen single-open I/O skeleton in a fresh namespace."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['LR146_io.py','prepare_LR146_record.py','audit_LR146_final.py','freeze_LR146_code.py','freeze_LR146_evidence.py']:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('LR146','LR149')
 s=s.replace('5790b7f40','adc09626c').replace('PASS_SCOPED_ZDB_GATEWAY_RECORD','PASS_SCOPED_FOLGER_EXHIBITION_RECORD')
 s=s.replace("len(q['actual_prepare_final_driver_cases'])==8","len(q['actual_prepare_final_driver_cases'])==10")
 s=s.replace('domain previously search exposed; root constructed navigation','prior-search-exposed institutional exhibition')
 s=s.replace('Constructed navigation','Prior search lead')
 with (R/'tools'/name.replace('LR146','LR149')).open('x',encoding='utf8',newline='\n') as f:f.write(s)
print('Fresh LR149 single-open I/O/audit skeleton; no source access')
