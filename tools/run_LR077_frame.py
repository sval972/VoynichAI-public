from pathlib import Path
import sys,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.openiti_source_frame import inspect_frame
verify_bindings(load('data/metadata/LR077_frame_method_freeze.json')['bindings'])
out=Path('results/LR077/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_openiti_source_frame'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==10
r=load('results/LR077_text_fetch.json');raw=Path(r['hops'][-1]['body']);d=inspect_frame(raw.read_bytes());dump(out/'source_frame.json',d)
registry=load('data/metadata/LR076_medical_candidate_records.json');candidate=registry['candidate_records'][0]
dump(Path('data/metadata/LR077_external_medical_candidate.json'),dict(status='ACQUIRED_CANDIDATE_NOT_FITTING',version_uri=candidate['fields']['version_uri'],source_file=raw.as_posix(),source_sha256=d['source_sha256'],bytes=d['bytes'],source_url=r['hops'][-1]['url'],metadata_index_record=candidate,source_frame='results/LR077/v1/source_frame.json',corpus_admission=False,fitting_dictionaries_changed=False,item_level_rights='UNKNOWN',measured_text_accuracy='UNKNOWN',related_versions_not_independent_samples=True,exposure=dict(raw_bytes_downloaded=True,automated_framing_scanned_entire_body=True,header_read_for_source_review=True,web_reader_opening_body_excerpt_exposed=True,no_external_holdout_claim=True,word_inventory_or_language_statistics_computed=False,native_protected_text_or_images_opened=False)))
print(dict(status='FRAMED_CANDIDATE_ONLY',bytes=d['bytes'],body_start_byte_offset=d['body_start_byte_offset']))
