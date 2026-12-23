"""Raw ZIP/zlib selected-document audit; no producer extraction imports."""
from pathlib import Path
from datetime import datetime,timezone
import sys,struct,zlib,hashlib,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','code_freeze','document_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E739_'+name+'.json')['bindings'])
check_guard('E739_DOCUMENT_EXTRACTION');reg=load('data/metadata/E739_preregistration.json');receipt=load('results/E739/v1/extraction_receipt.json');assert receipt['members_read']==len(receipt['documents'])==3 and [d['member'] for d in receipt['documents']]==reg['members']
body=Path('data/raw/external_methods/E737/v2/response_body.bin').read_bytes();headers={r['path']:r for r in load('results/E737/v2/header_inventory.json')['entries']}
for d in receipt['documents']:
    h=headers[d['member']];v=struct.unpack_from('<4s5H3I2H',body,h['local_header_offset']);assert v[0]==b'PK\x03\x04' and v[3]==h['compression']
    start=h['local_header_offset']+30;assert body[start:start+v[9]].decode('utf8' if v[2]&0x800 else 'cp437')==d['member'];start+=v[9]+v[10]
    compressed=body[start:start+h['compressed_size']];data=zlib.decompress(compressed,-15) if v[3]==8 else compressed
    assert len(data)==d['bytes']==h['uncompressed_size'] and f'{zlib.crc32(data):08x}'==d['crc32']==h['crc32'] and hashlib.sha256(data).hexdigest()==d['sha256']==sha(d['raw_path']) and data==Path(d['raw_path']).read_bytes()
    lines=data.decode('utf8').splitlines();assert len(lines)==d['lines'] and Path(d['numbered_path']).read_bytes()==('\n'.join(f'{i+1:04d}: '+s for i,s in enumerate(lines))+'\n').encode('utf8')
codebook=Path('literature/raw/E739/CODEBOOK.md').read_text(encoding='utf8');source=Path('literature/raw/E739/SOURCE_DATA.md').read_text(encoding='utf8');validation=Path('literature/raw/E739/VALIDATION_INSTRUCTIONS.txt').read_text(encoding='utf8')
anchors=[('CODEBOOK.md',9,'<->'),('CODEBOOK.md',16,'mean length of preceding tokens'),('CODEBOOK.md',17,'mean length of following tokens'),('SOURCE_DATA.md',8,'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),('SOURCE_DATA.md',18,'not the initial extraction'),('VALIDATION_INSTRUCTIONS.txt',6,'without using the automatic quality class'),('VALIDATION_INSTRUCTIONS.txt',13,'If a second annotator'),('VALIDATION_INSTRUCTIONS.txt',15,'contact sheets are not redistributed')]
for file,line,anchor in anchors:assert anchor in (Path('literature/raw/E739')/file).read_text(encoding='utf8').splitlines()[line-1]
advertised=re.findall(r'`([0-9a-f]{64})`',source);assert len(advertised)==2
existing=load('data/metadata/download_manifest.json')['ZL'];assert existing['sha256']==advertised[1]
outdir=Path('results/E739/v1');dump(outdir/'source_identity_comparison.json',dict(utc=datetime.now(timezone.utc).isoformat(),advertised_ZL3a_sha256=advertised[0],advertised_ZL3b_sha256=advertised[1],existing_ZL_metadata_sha256=existing['sha256'],ZL3b_matches_existing_metadata=True,source_transcription_bytes_opened=False,two_ZL_editions_not_independent_witnesses=True,license_documentation_difference=dict(external_document='Author says no explicit redistribution license identified',existing_manifest=existing['license'],existing_license_source=existing['license_source'],resolved=False,existing_source_metadata_unchanged=True)))
dump(Path('data/metadata/E739_documentary_quarantine.json'),dict(utc=datetime.now(timezone.utc).isoformat(),all_document_native_examples_folio_ids_and_pooled_validation_counts='DOCUMENTARY_ONLY_NOT_FEATURES_OR_NEW_CONFIRMATION',example_folio_ids=['f2r','f2v'],validation_sample_counts='READ_AS_METHOD_DESCRIPTION_ONLY',protected_geometry_or_manual_annotation_values_read=False,split_or_existing_exposure_metadata_unchanged=True))
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P1='PASS',P2='NOT_READY_EXACT_IMAGE_AND_GLYPH_MEASUREMENT_FRAME_UNSPECIFIED',P3='PARTIAL_TASKS_AND_DESIRED_SECOND_ANNOTATOR_RULE_STATED_ACTUAL_ANNOTATORS_OR_BLINDING_UNKNOWN',documents=3,bytes=sum(d['bytes'] for d in receipt['documents']),lines=sum(d['lines'] for d in receipt['documents']),all_selected_bytes_CRC_SHA256_and_numbered_lines_checked=True,claim_anchors=len(anchors),ZL3b_metadata_identity_match=True,license_difference_preserved_unresolved=True,no_corpus_or_measurement_table_read=True,producer_or_zipfile_imports=False,shared_zlib_primitive=True,limits='Documentation definition/provenance audit, not physical measurement or human validation accuracy')
p=outdir/'independent_audit.json';assert not p.exists();dump(p,out);print(out)
