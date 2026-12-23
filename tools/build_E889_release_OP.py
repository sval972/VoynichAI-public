from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E889_io as io
archive=io.BASE+'/pre_freeze_editions/E889_reader_before_diagnostic_whitelist.py.bin';io.local(archive).parent.mkdir(parents=True);p=R/'tools/E889_reader.py';io.local(archive).open('xb').write(p.read_bytes());s=p.read_text(encoding='utf8').replace("diagnostic=p['diagnostic']","diagnostic=p['diagnostic'] if p['diagnostic'] in [None,'FIXED_SOURCE_OR_EXCLUSIVE_COPY_REFUSED','FIXED_SOURCE_OR_CURRENT_COPY_IDENTITY_REFUSED'] else 'UNKNOWN_OMITTED'");p.write_bytes(s.encode('utf8'))
for old,new in [('issue_E886_launch_permit.py','issue_E889_launch_permit.py'),('prepare_E886_reading.py','prepare_E889_reading.py')]:
 s=(R/'tools'/old).read_text(encoding='utf8').replace('E886','E889');ast.parse(s);(R/'tools'/new).open('x',encoding='utf8').write(s)
print('E889 diagnostic whitelist and release support prepared before qualification or actual copy')
