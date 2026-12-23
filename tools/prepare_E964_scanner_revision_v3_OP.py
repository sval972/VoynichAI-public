"""Correct the code-revision helper's CRLF match; preserve both failed attempts."""
from pathlib import Path
import sys,runpy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert read('logs/storage_resume_2026_10_03/OP_E964_stage_preparation_v2_guard.json')['worker_returncode']==1
assert not(R/'tools/E964_project_B_v2.py').exists()and not(R/'results/E964/v1/raw').exists()
s=(R/'tools/prepare_E964_scanner_revision_v2_OP.py').read_bytes().decode();old='s=p.read_bytes().decode();old=';assert old in s;s=s.replace(old,'s=p.read_bytes().decode().replace(chr(13)+chr(10),chr(10));old=');s=s.replace('OP_E964_stage_preparation_v2','OP_E964_stage_preparation_v3');s=s.replace("('_v2'if suffix in ['stage_preparation','qualification','freeze']else'_v1')","('_v3'if suffix=='stage_preparation'else'_v2'if suffix in ['qualification','freeze']else'_v1')");ast.parse(s);p=R/'tools/prepare_E964_scanner_revision_v3_body.py';p.open('xb').write(s.encode());runpy.run_path(str(p),run_name='__main__')
write('data/metadata/E964_revision_helper_failure_note.json',dict(utc=now(),helper_v2_failed_before_any_created_revision_file=True,cause='Old code uses CRLF; helper expected LF during a multiline replacement.',original_failed_helper_and_guard_retained=True,v3_normalizes_new_code_edition_only_original_code_bytes_preserved=True,shell_edit_parser_refused_before_python_execution=True,new_body_SHA256=sha(p.relative_to(R)),no_source_operation_or_scientific_partial=True));print('E964 helper CRLF mismatch corrected before v2 qualification; original failures retained.')
