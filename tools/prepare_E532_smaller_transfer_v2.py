from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.research_checkpoint_helpers_scoped_v3 import check_guard
for tag in ['E532_RESUMABLE_RAW_IMAGE_ACQUISITION','E532_RESUMABLE_RAW_IMAGE_ATTEMPT_002','E532_RESUMABLE_RAW_IMAGE_ATTEMPT_003','E532_RESUMABLE_RAW_IMAGE_ATTEMPT_004']:check_guard(tag)
source=Path('tools/download_E532_images.py').read_text(encoding='utf8')
replacements=[
("from src.corpus.range_chunk_integrity import planned_ranges,validate_response,verify_chunk,assemble","from src.corpus.range_chunk_integrity import validate_response,verify_chunk,assemble\nfrom src.corpus.mixed_range_plan import mixed_ranges"),
("data/metadata/E532_preregistration.json","data/metadata/E532_preregistration_v2.json"),
("Path('results/E532/v1')","Path('results/E532/v2')"),
("chunks=raw/'chunks'","chunks=raw/'chunks_v2'"),
("'tests.test_range_chunk_integrity'","'tests.test_range_chunk_integrity','tests.test_mixed_range_plan'"),
("'Ran 10 tests'","'Ran 16 tests'"),
("planned_ranges(total,p['chunk_bytes'])","mixed_ranges(p['prefix_chunks'],total,p['chunk_bytes'])"),
("complete=chunks/f'chunk_{index:04d}_{left:010d}_{right:010d}.bin';receiptpath=receipts/f'chunk_{index:04d}.json'","complete=Path(p['prefix_chunks'][index]['raw_path']) if index<len(p['prefix_chunks']) else chunks/f'chunk_{index:04d}_{left:010d}_{right:010d}.bin';receiptpath=Path(p['prefix_receipt_paths'][index]) if index<len(p['prefix_chunks']) else receipts/f'chunk_{index:04d}.json'"),
("assert r['start']==left and r['end']==right and r['raw_path']==complete.as_posix();verify_chunk","assert r['start']==left and r['end']==right and r['raw_path']==complete.as_posix();assert index>=len(p['prefix_chunks']) or r==p['prefix_chunks'][index];verify_chunk"),
("candidate=raw/f'assembly_attempt_{i:03d}.partial'","candidate=raw/f'assembly_v2_attempt_{i:03d}.partial'"),
("manifest=dict(status='VERIFIED_COMPRESSED_SOURCE_ONLY'","manifest=dict(acquisition_version=2,inherited_prefix_chunks=len(p['prefix_chunks']),status='VERIFIED_COMPRESSED_SOURCE_ONLY'")]
for old,new in replacements:
    assert old in source,old
    source=source.replace(old,new)
target=Path('tools/download_E532_images_v2.py');assert not target.exists();target.write_text(source,encoding='utf8')
