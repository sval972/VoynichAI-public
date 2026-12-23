from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
scope='E951';original='data/metadata/E951_E951_release_whitespace_v1_whitespace_exception.json';record=read(original)
captures={}
for tag in ['E951_release_check_v1','E951_release_whitespace_v1','E951_release_whitespace_final_v1']:
 for name in ['stdout','stderr']:
  path='logs/operational_lint/'+tag+'/'+name+'.bin';assert(R/path).is_file();captures[path]=sha(path)
write('data/metadata/E951_lint_capture_preservation_note.json',dict(utc=now(),reason='Owned PDF required xref spaces are also present in retained raw lint captures; v2 second check stopped because such captures were not frozen source paths. Preserve failure and add a narrowly hash-bound operational-capture role, without displaying raw lines.',original_exception_record=original,original_exception_SHA256=sha(original),originating_owned_source_hashes=record['source_paths'],retained_lint_capture_hashes=captures,failed_v2_check_tag='E951_release_whitespace_final_v1',failed_v2_metadata_record_absent=True,scientific_code_protocol_and_source_bytes_unchanged=True,not_original_experiment_P0_partial=True))
s=(R/'tools/note_scope_preserved_whitespace_OP_v2.py').read_text()
needle="folder=R/'logs/operational_lint'/tag;"
addition="""capture_bindings={};notice='data/metadata/'+scope+'_lint_capture_preservation_note.json'
if (R/notice).exists():
 note=read(notice)
 for path,h in note['originating_owned_source_hashes'].items():assert path in bindings and bindings[path]==h and sha(path)==h
 for path,h in note['retained_lint_capture_hashes'].items():
  assert path.startswith('logs/operational_lint/'+scope+'_')and path.endswith(('/stdout.bin','/stderr.bin'))and sha(path)==h
  capture_bindings[path]=h
 bindings.update(capture_bindings)
"""
assert s.count(needle)==1;s=s.replace(needle,addition+needle,1)
s=s.replace('assert owned_pdf or extracted_text,path','retained_capture=path in capture_bindings\n  assert owned_pdf or extracted_text or retained_capture,path\n  if retained_capture:\n   raw=(R/path).read_bytes();assert kind==\'trailing whitespace\'and re.fullmatch(rb\'\\++\\d{10} \\d{5} [nf] \',raw.split(b\'\\n\')[n-1])')
s=s.replace("role='OWNED_PDF_XREF'if owned_pdf else'PRESERVED_EXTRACTOR_RAW_TEXT'","role='OWNED_PDF_XREF'if owned_pdf else'PRESERVED_OPERATIONAL_LINT_CAPTURE'if retained_capture else'PRESERVED_EXTRACTOR_RAW_TEXT'")
s=s.replace('note_scope_preserved_whitespace_OP_v2.py','note_scope_preserved_whitespace_OP_v3.py')
s=s.replace('and retained unmodified extractor-text files excluded','and retained unmodified extractor-text or explicitly hash-bound operational lint captures excluded')
ast.parse(s);(R/'tools/note_scope_preserved_whitespace_OP_v3.py').open('xb').write(s.encode())
print('Owned raw lint captures hash-bound; original v2 failure preserved and separate v3 helper created without displaying raw lines.')
