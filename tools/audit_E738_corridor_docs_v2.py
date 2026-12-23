"""Selected-member extraction audit using raw local headers and zlib only."""
from pathlib import Path
from datetime import datetime,timezone
import sys,struct,zlib,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','code_freeze','document_freeze','audit_code_freeze','audit_code_freeze_v2']:verify_bindings(load('data/metadata/E738_'+name+'.json')['bindings'])
check_guard('E738_DOCUMENT_EXTRACTION');body=Path('data/raw/external_methods/E737/v2/response_body.bin').read_bytes();headers={r['path']:r for r in load('results/E737/v2/header_inventory.json')['entries']};selected=load('results/E737/v2/documentation_selection.json')['selected'];receipt=load('results/E738/v1/extraction_receipt.json')
assert receipt['members_read']==len(receipt['documents'])==len(selected)==2
for doc,s in zip(receipt['documents'],selected):
    assert doc['member']==s['path'];h=headers[s['path']];vals=struct.unpack_from('<4s5H3I2H',body,h['local_header_offset']);sig,ver,flags,method,tm,dt,crc,csize,usize,nlen,xlen=vals;assert sig==b'PK\x03\x04' and method==h['compression'] and not flags&1
    at=h['local_header_offset']+30;name=body[at:at+nlen].decode('utf8' if flags&0x800 else 'cp437');assert name==doc['member'];at+=nlen+xlen;encoded=body[at:at+h['compressed_size']]
    decoded=zlib.decompress(encoded,-15) if method==8 else encoded
    assert len(decoded)==doc['bytes']==h['uncompressed_size'] and f'{zlib.crc32(decoded):08x}'==doc['crc32']==h['crc32'] and hashlib.sha256(decoded).hexdigest()==doc['sha256']==sha(doc['raw_path'])
    assert decoded==Path(doc['raw_path']).read_bytes();lines=decoded.decode('utf8').splitlines();assert len(lines)==doc['lines']
    assert Path(doc['numbered_path']).read_bytes()==('\n'.join(f'{i+1:04d}: '+line for i,line in enumerate(lines))+'\n').encode('utf8').replace(bytes([10]),bytes([13,10]))
readme=Path('literature/raw/E738/README.md').read_text(encoding='utf8');license=Path('literature/raw/E738/LICENSE.md').read_text(encoding='utf8')
assert all(s in readme for s in ['historical extraction from the original facsimiles was not preserved as a single end-to-end pipeline','not from the raw images','not** the source','47 physical folios','ZL3a and ZL3b'])
assert all(s in license for s in ['documentation','CC BY 4.0','MIT','source data are excluded'])
dump(Path('data/metadata/E738_documentary_quarantine.json'),dict(utc=datetime.now(timezone.utc).isoformat(),all_README_native_pooled_counts_and_folio_references='DOCUMENTARY_METADATA_ONLY_NOT_EMPIRICAL_CONFIRMATION',examples_not_used_as_features_priors_tests_or_semantic_anchors=True,no_source_tables_or_protected_values_read=True))
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P1='PASS',P2='NOT_READY_EXACT_IMAGE_COORDINATE_SEMANTICS_NOT_ESTABLISHED_BY_TWO_DOCS',P3='PASS_DEPOSIT_AND_SOURCE_RIGHTS_SCOPES_SEPARATE',documents=2,bytes=sum(d['bytes'] for d in receipt['documents']),lines=sum(d['lines'] for d in receipt['documents']),README_lines=65,LICENSE_lines=9,all_selected_bytes_CRC_SHA256_and_numbered_lines_checked=True,source_claim_anchors_checked=True,producer_or_zipfile_imports=False,shared_zlib_primitive=True,numbered_derivative_line_endings='WINDOWS_CRLF',v1_LF_assumption_failure_preserved=True,raw_image_extraction_pipeline='AUTHOR_SAYS_NOT_PRESERVED_END_TO_END',no_geometry_or_annotation_truth=True)
assert out['lines']==74;p=Path('results/E738/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
