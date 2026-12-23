from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1088_io as io
def put(p,t):io.local(p).open('x',encoding='utf8',newline='\n').write(t)
t=io.local('tools/E1086_driver.py').read_text().replace('E1086','E1088').replace("value['physical_PDF_page']==1","value['physical_PDF_page']==2").replace("else:io.verify();","else:io.verify();")
t=t.replace("if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))","if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'));io.verify(io.OWNED_MANIFEST)")
t=t.replace("v['status']in ['COMPLETE','CONTRACT_REFUSAL']and (v['projection']is None)==(v['status']=='CONTRACT_REFUSAL')","v['status']in ['COMPLETE','CONTRACT_REFUSAL','RUNTIME_GATE_REFUSAL']and (v['projection']is None)==(v['status']!='COMPLETE')")
t=t.replace("                if v['projection']is not None:","                assert type(v['runtime_gate_pass'])is bool and type(v['reader_callback_entries'])is int and v['runtime_gate_pass']is ledger['runtime_gate_pass']and v['reader_callback_entries']==ledger['reader_callback_entries']==(1 if v['runtime_gate_pass']else 0)and v['runtime_gate_pass']is (v['status']!='RUNTIME_GATE_REFUSAL')\n                if v['projection']is not None:")
t=t.replace('TWO_COMPLETE_FIRST_PAGE_TEXT_WITNESSES','TWO_COMPLETE_SECOND_PAGE_TEXT_WITNESSES').replace('FIRST_PAGE_EXTRACTION_DISAGREEMENT','SECOND_PAGE_EXTRACTION_DISAGREEMENT')
assert 'io.verify(io.OWNED_MANIFEST)'in t and "value['physical_PDF_page']==2"in t and "'RUNTIME_GATE_REFUSAL'"in t;put('tools/E1088_driver.py',t)
for action,fn in [('freeze','freeze'),('launch','launch'),('final','actual'),('prepare','prepare'),('record','record')]:put('tools/run_E1088_'+action+'_OP.py',"from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1088_lifecycle import "+fn+'\n'+fn+'()\n')
put('tools/checkpoint_E1088_OP.py',io.local('tools/checkpoint_E1087_OP.py').read_text().replace('E1087','E1088').replace("'301'","'302'"))
print('E1088 second-page driver and prospective entrypoints prepared; no source extraction.')
