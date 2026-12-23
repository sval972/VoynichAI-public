from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E942_io as io
assert not io.local(io.RAW).exists()and not io.local(io.FREEZE).exists()
g=io.read('logs/storage_resume_2026_10_03/OP_E942_qualification_v3_guard.json');assert g['worker_returncode']==1
src='tools/E942_driver.py';dest='tools/E942_driver_universal_newline_v3.py.bin';io.local(dest).open('xb').write(io.local(src).read_bytes());assert not io.local(io.BASE+'/qualification/v3/run_positive_final.json').exists()
text=io.local('tools/qualify_E942_v3.py').read_text('utf8').replace("q=io.BASE+'/qualification/v3';","q=io.BASE+'/qualification/v4';").replace("io.BASE+'/qualification_v3.json'","io.BASE+'/qualification_v4.json'");ast.parse(text);io.local('tools/qualify_E942_v4.py').open('x',encoding='utf8',newline='\n').write(text)
io.write('data/metadata/E942_pre_source_newline_repair.json',dict(utc=io.now(),preserved_failed_driver=dest,preserved_failed_driver_SHA256=io.sha(dest),failed_qualification='OP_E942_qualification_v3',failed_owned_final_ABSENT=io.BASE+'/qualification/v3/run_positive_final.json',reason='Owned PDFium positive produced CRLF; read_text universal-newline conversion changed prefix during final verification. Reread raw bytes then strict UTF8, preserving CRLF.',no_source_before_repair=True,no_predicate_or_fixture_change=True,new_qualification_subtree=io.BASE+'/qualification/v4',no_original_P0_partial=True))
print('E942 original newline defect and missing owned final preserved; fresh v4 harness created.')
