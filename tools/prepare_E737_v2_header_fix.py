from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
src=Path('src/corpus/zip_header_inventory.py').read_text(encoding='utf8');old='name=info.filename;path=PurePosixPath(name);';assert src.count(old)==1;src=src.replace(old,'name=info.orig_filename;path=PurePosixPath(name);')
old="seen.add(name.casefold());total+=";assert src.count(old)==1;src=src.replace(old,"if info.filename!=name:raise ValueError('Original member name was normalized')\n        seen.add(name.casefold());total+=")
p=Path('src/corpus/zip_header_inventory_v2.py');assert not p.exists();p.write_text(src,encoding='utf8')
t=Path('tests/test_zip_header_inventory.py').read_text(encoding='utf8');t=t.replace('from src.corpus.zip_header_inventory import','from src.corpus.zip_header_inventory_v2 import');t=t.replace('i.header_offset=0;return i','i.header_offset=0;i.CRC=0;return i');t+='\n    def test_raw_name_nul_not_silently_truncated(self):\n        i=info(\"safe\"+chr(0)+\"hidden\")\n        with self.assertRaises(ValueError):inventory_headers(HeaderOnly([i]))\n    def test_raw_backslash_not_normalized(self):\n        i=info(\"a\"+chr(92)+\"b\")\n        with self.assertRaises(ValueError):inventory_headers(HeaderOnly([i]))\n'
p=Path('tests/test_zip_header_inventory_v2.py');assert not p.exists();p.write_text(t,encoding='utf8')
t=Path('tools/run_E737_corridor_archive.py').read_text(encoding='utf8')
for old,new in [('src.corpus.zip_header_inventory import','src.corpus.zip_header_inventory_v2 import'),('tests.test_zip_header_inventory import','tests.test_zip_header_inventory_v2 import'),('E737_code_freeze.json','E737_code_freeze_v2.json'),("Path('results/E737/v1')","Path('results/E737/v2')"),("Path('data/raw/external_methods/E737')","Path('data/raw/external_methods/E737/v2')")]:assert t.count(old)==1;t=t.replace(old,new)
p=Path('tools/run_E737_corridor_archive_v2.py');assert not p.exists();p.write_text(t,encoding='utf8')
paths=['src/corpus/zip_header_inventory_v2.py','tests/test_zip_header_inventory_v2.py',p.as_posix(),'tools/prepare_E737_v2_header_fix.py','logs/E737_v1_preacquisition_fixture_failure.md']
p=Path('data/metadata/E737_code_freeze_v2.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_first_network_attempt=True,reason='Preacquisition fixture/raw-name correctness repair',bindings={q:sha(q) for q in paths}))
