from pathlib import Path
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.metadata_index_match_literal_v2 import match_metadata_tsv
for n in ['preregistration','metadata_source_freeze','match_method_freeze','literal_TSV_amendment_v2']:verify_bindings(load('data/metadata/LR076_'+n+'.json')['bindings'])
out=Path('results/LR076/v2');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_metadata_index_match_literal_v2'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==8
source=Path(load('data/metadata/LR076_metadata_source_freeze.json')['metadata_body']);raw=source.read_bytes();text=raw.decode('utf-8-sig');found=match_metadata_tsv(text);dump(out/'metadata_matches.json',found);dump(out/'summary.json',dict(status='METADATA_MATCH_COMPLETE',source_path=source.as_posix(),source_sha256=sha(source),source_bytes=len(raw),utf8_BOM=raw.startswith(b'\xef\xbb\xbf'),metadata_records=found['metadata_records'],matched_records=len(found['matches']),patterns=found['patterns'],fixtures=8,corpus_texts_acquired=0,no_source_word_statistics=True));print(dict(status='MATCHED_METADATA',metadata_records=found['metadata_records'],matched_records=len(found['matches']),headers=found['headers']))
