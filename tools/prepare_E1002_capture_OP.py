from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
source=(R/'data/metadata/E999_capture_code.js.txt').read_text();source=source.replace('E999','E1002');lines=source.splitlines();lines=[('const args='+json.dumps(io.read(io.SOURCE)['call'],separators=(',',':'))+';')if line.startswith('const args=')else line for line in lines];code='\n'.join(lines)+'\n';(R/'data/metadata/E1002_capture_code.js.txt').open('x',encoding='utf8',newline='\n').write(code)
for name in ['load_E999_capture_source_OP.py','check_E999_capture_readiness_OP.py','E999_clock.py']:
 s=(R/'tools'/name).read_text().replace('E999','E1002');ast.parse(s);(R/'tools'/name.replace('E999','E1002')).open('x',encoding='utf8').write(s)
io.write('data/metadata/E1002_capture_preparation.json',dict(utc=io.now(),own_orchestration_only_not_source_code=True,before_sole_external_request=True,capture_code_SHA256=io.sha('data/metadata/E1002_capture_code.js.txt'),exact_args=io.read(io.SOURCE)['call'],no_external_call_made=True));print('E1002 exact sole-open orchestration and gated clock/readiness/loader prepared, not executed.')
