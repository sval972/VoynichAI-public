from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
g=io.read('logs/storage_resume_2026_10_03/OP_E919_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and not g['storage_events']
assert not io.local(io.BASE).exists()
path='tools/qualify_E919.py';old=io.local(path).read_bytes();preserved='tools/qualify_E919_v1_runtime_import_failure.py.bin'
with io.local(preserved).open('xb')as f:f.write(old)
s=old.decode('utf8').replace('from pypdf import PdfWriter\n','').replace("from tools.E911_contract import png as PA\n",'')
s=s.replace("root=io.BASE+'/qualification';", "root=io.BASE+'/qualification/v2';")
start=s.index(" path=root+'/'+name+'.pdf';writer=PdfWriter()")
stop=s.index(" dest=root+'/'+name+'_work'",start)
s=s[:start]+''' path=root+'/'+name+'.pdf'
 t=io.owned([io.BUNDLED,'-B','-X','utf8','tools/E919_owned_fixture.py','make',path,str(count),str(rotation)],root+'/make_'+name,20)
 io.write(root+'/make_'+name+'_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']
'''+s[stop:]
s=s.replace("assert PA(first['path'],first['pixels'])==PB(first['path'],first['pixels'])", "assert {k:v for k,v in first.items()if k!='PDF_page'}==PB(first['path'],first['pixels'])")
start=s.index('for fn in [PA,PB]:');stop=s.index("crc=root+'/bad_CRC.png'",start)
s=s[:start]+'''t=io.owned([io.BUNDLED,'-B','-X','utf8','tools/E919_owned_fixture.py','png',bad,root+'/bad_dimensions_result.json',str(first['pixels'][0]),str(first['pixels'][1])],root+'/bad_dimensions_check',20)
io.write(root+'/bad_dimensions_check_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']and not io.read(root+'/bad_dimensions_result.json')['ready']
try:PB(bad,first['pixels'])
except ValueError:pass
else:raise AssertionError('bad dimensions accepted by reference')
'''+s[stop:]
ast.parse(s);io.local(path).write_bytes(s.encode('utf8'))
io.write('data/metadata/E919_pre_source_runtime_import_addendum.json',dict(utc=io.now(),original_script=preserved,original_script_SHA256=io.sha(preserved),
 failed_guard='OP_E919_qualification_v1',failure='BASE lackedpypdf import before fixture creation',new_qualification_folder=io.BASE+'/qualification/v2',
 correction='Explicit owned BUNDLED fixture creation/Pillow entry, BASE coordinator unchanged; no package/environment install',
 criteria_expected_outcomes_unchanged=True,no_actual_request_or_scientific_source_rerun=True))
print('Pre-fixture runtime import failure preserved; explicit bundled child entries added, no source request.')
