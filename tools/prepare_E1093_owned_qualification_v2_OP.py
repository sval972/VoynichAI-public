from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
t=(R/'tools/qualify_E1093_owned_OP.py').read_text().replace("+'/owned/controls'","+'/owned/controls_v2'").replace("'nul'","'embedded_zero'").replace('E1093_owned_qualification.json','E1093_owned_qualification_v2.json')
t=t.replace("(root+'/absent.bin',f['SHA256'],65536)","(root+'/absent.bin',f['SHA256'],65536),(root+'/NUL.bin',f['SHA256'],65536)")
ast.parse(t);(R/'tools/qualify_E1093_owned_v2_OP.py').open('x',encoding='utf8').write(t)
write('data/metadata/E1093_owned_v1_harness_failure.json',dict(utc=now(),failed_edition='tools/qualify_E1093_owned_OP.py',failed_edition_SHA256=sha('tools/qualify_E1093_owned_OP.py'),failure='Owned harness named an embedded-zero-byte fixture nul.bin, a reserved Windows device name. No ordinary fixture file was created; production helper is_file guard refused before writer.',source_APIs=0,actual_console_trials=0,original_guard_and_files_preserved=True,new_edition='tools/qualify_E1093_owned_v2_OP.py',production_helper_unchanged=True))
print('E1093 failed owned harness retained; new v2 uses ordinary embedded_zero filename and tests device refusal. No source/actual trial.')
