"""Independent byte boundary/hash checks, no production frame parser import."""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['frame_method_freeze','frame_output_freeze']:verify_bindings(load('data/metadata/LR077_'+n+'.json')['bindings'])
check_guard('LR077_SOURCE_FRAME_INSPECTION')
r=load('results/LR077_text_fetch.json');h=r['hops'][-1];b=Path(h['body']).read_bytes();d=load('results/LR077/v1/source_frame.json');p=load('data/metadata/LR077_external_medical_candidate.json')
assert len(b)==h['bytes']==d['bytes']==p['bytes'] and hashlib.sha256(b).hexdigest()==h['sha256']==d['source_sha256']==p['source_sha256']
marker=b'#META#Header#End#';assert b.count(marker)==1 and b'\0' not in b
prefix,suffix=b.split(marker);header=prefix+marker;offset=len(header);assert b.startswith(b'######OpenITI#') and header.decode('utf8')==d['header_text']
assert d['body_start_byte_offset']==offset and d['header_end_character_offset']==len(header.decode('utf8')) and d['body_bytes']==len(suffix) and d['body_sha256']==hashlib.sha256(suffix).hexdigest()
assert d['header_metadata_lines']==[line for line in header.decode('utf8').splitlines(keepends=True) if line.startswith('#META# ')]
assert d['CRLF_count']==b.count(bytes([13,10])) and d['bare_LF_count']==b.count(bytes([10]))-d['CRLF_count'] and d['bare_CR_count']==b.count(bytes([13]))-d['CRLF_count'] and d['final_LF']==b.endswith(bytes([10]))
assert d['has_page_marker_prefix']==(b'PageV' in suffix) and d['has_continuation_marker']==(b'~~' in suffix) and not p['corpus_admission'] and not p['fitting_dictionaries_changed']
assert p['version_uri']==load('data/metadata/LR077_preregistration.json')['version_uri'] and not p['exposure']['word_inventory_or_language_statistics_computed']
dump(Path('results/LR077/v1/independent_frame_audit.json'),dict(status='pass_exact_bytes_header_boundary_and_candidate_scope',all_complete=True,fixtures=10,bytes=len(b),source_sha256=d['source_sha256'],corpus_admission=False,tokenization_performed=False,no_frame_parser_import=True));print(dict(status='AUDITED_CANDIDATE_FRAME',bytes=len(b)))
