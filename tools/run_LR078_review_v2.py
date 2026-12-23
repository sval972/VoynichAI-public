from pathlib import Path
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.openiti_version_metadata_blocks_v2 import inspect_blocks
verify_bindings(load('data/metadata/LR078_method_v2_freeze.json')['bindings']);out=Path('results/LR078/v2');out.mkdir(parents=True,exist_ok=False)
stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_openiti_version_metadata_blocks_v2'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==9
r=load('results/LR078_raw_metadata_fetch.json');raw=Path(r['hops'][-1]['body']);d=inspect_blocks(raw.read_bytes());dump(out/'literal_metadata_blocks.json',d)
# Evidence pointers retain exact blocks instead of flattening continued values.
positions={}
for i,record in enumerate(d['records']):positions.setdefault(record['key_literal'],[]).append(i)
dump(out/'quality_readiness.json',dict(status='PARTIAL_DOCUMENTARY_SOURCE_QUALITY',source_metadata_sha256=d['source_sha256'],field_record_positions=positions,corpus_admission=False,measured_accuracy='UNKNOWN',item_level_rights='UNKNOWN',metadata_notes_require_literal_review=True,based_collated_annotator_date_placeholders_not_certification=True,digital_comparator_preparation='CAN_PROCEED_WITH_EXPLICIT_LIMITATIONS_UNDER_SEPARATE_PROTOCOL',native_language_or_glyph_claims_not_authorized=True))
print(dict(status='METADATA_REVIEWED',records=len(d['records']),bytes=d['bytes']))
