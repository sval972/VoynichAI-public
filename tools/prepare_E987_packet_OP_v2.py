from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E987_preregistration.json')['bindings'].items():assert sha(p)==h,p
assert not(R/'tools/E987_packet.py').exists()and not(R/'data/metadata/E987_code_preparation.json').exists()
s=(R/'tools/E979_packet.py').read_text(encoding='utf8').replace('E979','E987').replace('def load(path):','def load(path,expected_url):').replace("'https://api.github.com/repos/danielgaskell/voynich/git/blobs/cc34c01319d30fe66310765e54d97fca6a279264'",'expected_url ')
s=s.replace("('entity.bin','complete_entity_bytes','complete_entity_SHA256',2**20)","('entity.bin','complete_entity_bytes','complete_entity_SHA256',131072)").replace("('partial_entity.bin','partial_entity_bytes','partial_entity_SHA256',2**20+1)","('partial_entity.bin','partial_entity_bytes','partial_entity_SHA256',131073)").replace("p['partial_entity_bytes']!=2**20+1","p['partial_entity_bytes']!=131073")
ast.parse(s);(R/'tools/E987_packet.py').open('xb').write(s.encode())
write('data/metadata/E987_code_preparation.json',dict(utc=now(),version=2,original_preparation_v1_syntax_refusal_preserved=True,refusal='Generated unseparated expected_url/or token; failed AST before packet write, qualification, freeze or source request',completed_prior_generated_files_not_rerun=True,original_script_SHA256=sha('tools/prepare_E987_code_OP.py'),original_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E987_code_preparation_v1_guard.json'),packet_template_SHA256=sha('tools/E979_packet.py'),content_bodies_not_returned_or_saved_in_tracked_outputs=True,independent_base64_and_format_scans=True,no_source_request=True))
print('E987 missing packet module syntax corrected in separate prequalification preparation; original failed generator preserved.')
